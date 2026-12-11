"""NHL data gate: pin an archived V11 run folder (inputs, outputs, receipts) in the model-data store.

NHL V11 run folders carry no archive seal, so this module hashes every file itself. Each folder is pinned as one
``RESEARCH`` run against ``NHL_V11_BETSHEET_AUTHORITY_20261128`` (a CHALLENGER with no scoring or wagering authority,
migration 0015). Account data is never imported. A file is left out, and only its relative path and the reason are listed in the
pinned ``PIN_MANIFEST.json``, when (1) its name contains an account word (``actual``, ``account``, ``ledger``, ``pnl``,
``wager``, ``ticket``, ``bankroll``, ``balance``), (2) it is a CSV whose header has an account column, or (3) it is a
SQLite file that is not a V11 research-state ``nhl.sqlite`` (exactly the ``v11_state`` tables, no others). The guard is
fail-closed on names, CSV headers and SQLite tables; JSON and text content are not scanned, so review ``pin --dry-run``
before pinning a new kind of folder.

Pinning is idempotent. The run id contains a digest of the folder's (path, SHA-256) list, so changed bytes make a new
run id and a pinned run is never overwritten. Always run against a copy of ``gambling.sqlite`` first.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Optional

from .store import ModelDataError, open_store

ACTOR = "nhl-data-gate"
RELEASE_ID = "NHL_V11_BETSHEET_AUTHORITY_20261128"
MANIFEST_NAME = "PIN_MANIFEST.json"
ACCOUNT_WORDS = ("actual", "account", "ledger", "pnl", "wager", "ticket", "bankroll", "balance")
ACCOUNT_COLUMNS = ("actual", "account", "pnl", "ticket", "wager", "balance", "payout", "stake_usd", "net_usd",
                   "profit_usd", "bet_id", "transaction")
INPUT_DIRS = {"paste_intake", "intake", "state_snapshot", "asof"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def account_reason(rel: str, data: bytes) -> Optional[str]:
    """Why a file must not be pinned, or None. Fail-closed on name, CSV header and SQLite tables."""
    name = Path(rel).name.lower()
    word = next((w for w in ACCOUNT_WORDS if w in name), None)
    if word:
        return f"name contains '{word}'"
    if name.endswith(".csv"):
        header = data.split(b"\n", 1)[0].decode("utf-8", "replace").lower()
        col = next((c for c in ACCOUNT_COLUMNS if c in header), None)
        if col:
            return f"CSV header has an account column ('{col}')"
    if name.endswith((".sqlite", ".sqlite3", ".db")):
        return _sqlite_reason(name, data)
    return None


def _sqlite_reason(name: str, data: bytes) -> Optional[str]:
    import os
    import sqlite3
    import tempfile
    from gambling.betsheets.nhl.v11_state import TABLES
    if name != "nhl.sqlite":
        return "SQLite file other than nhl.sqlite"
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "x.sqlite")
        with open(path, "wb") as fh:
            fh.write(data)
        try:
            con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
            tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            con.close()
        except sqlite3.Error:
            return "unreadable SQLite file"
    extra = tables - set(TABLES) - {"sqlite_sequence"}
    return f"SQLite tables outside the V11 state schema: {sorted(extra)}" if extra else None


def role_for(rel: str) -> str:
    p = Path(rel)
    name = p.name.lower()
    if name == MANIFEST_NAME.lower() or "receipt" in name or name in ("manifest.json", "execution.log"):
        return "MANIFEST"
    if INPUT_DIRS & {part.lower() for part in p.parts[:-1]} or (len(p.parts) == 1 and name.endswith(".txt")):
        return "INPUT"
    return "EXPECTED_OUTPUT"


def scan(run_dir: Path) -> tuple[list[tuple[str, bytes]], list[dict]]:
    """Return ``([(relative path, bytes)], [{path, reason}] excluded)``. Symlinks are refused."""
    files, excluded = [], []
    for p in sorted(Path(run_dir).rglob("*")):
        if p.is_symlink():
            raise ModelDataError(f"{p}: symlinks are not pinned")
        if not p.is_file():
            continue
        rel = p.relative_to(run_dir).as_posix()
        if rel == MANIFEST_NAME:
            continue
        data = p.read_bytes()
        reason = account_reason(rel, data)
        if reason:
            excluded.append({"path": rel, "reason": reason})
        else:
            files.append((rel, data))
    return files, excluded


def run_id_for(run_date: str, files: list[tuple[str, bytes]]) -> str:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", run_date):
        raise ModelDataError("run date must be YYYY-MM-DD")
    tree = digest(json.dumps([[r, digest(b)] for r, b in files], sort_keys=True).encode())
    return f"NHL_V11_RESEARCH_{run_date}_{tree[:12]}"


def dry_run(run_dir: Path, run_date: str) -> dict:
    """What ``pin_run`` would pin and leave out, without touching any database."""
    files, excluded = scan(Path(run_dir))
    return {"run_id": run_id_for(run_date, files) if files else None,
            "pinned": [{"path": r, "role": role_for(r), "bytes": len(b)} for r, b in files], "excluded": excluded}


def pin_run(store, run_dir: Path, run_date: str, label: str = "") -> dict:
    """Pin one run folder. Returns ``{run_id, new_pins, existing_pins, files, excluded}``."""
    run_dir = Path(run_dir)
    if not run_dir.is_dir():
        raise ModelDataError(f"{run_dir} is not a folder")
    files, excluded = scan(run_dir)
    if not files:
        raise ModelDataError(f"{run_dir}: nothing to pin")
    rid = run_id_for(run_date, files)
    manifest = {"format": "nhl-run-pins/1", "run_id": rid, "run_date": run_date, "label": label,
                "release_id": RELEASE_ID,
                "files": [{"path": r, "sha256": digest(b), "bytes": len(b)} for r, b in files],
                "excluded_account_files": excluded}
    mdata = json.dumps(manifest, indent=2, sort_keys=True).encode()
    files = files + [(MANIFEST_NAME, mdata)]
    new = existing = 0
    with store.tx():
        for rel, data in files:
            if not store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256=?", (digest(data),)):
                store.register_source(data, rel, "MODEL_INTERNAL", f"NHL V11 archived run {rid}: {rel}", ACTOR)
        scorer = {"pipeline": "NHL V11 archived run (produced outside this pipeline)", "production_authority": False,
                  "account_files_excluded": len(excluded)}
        store.register_run(rid, "RESEARCH", [RELEASE_ID], {}, scorer, sport="NHL", input_cutoff_utc=None,
                           notes=f"Archived NHL V11 run pinned from a folder; research only. {label}".strip())
        previous = {p: (role, sha) for p, role, sha, _ in store.run_inputs(rid)}
        for rel, data in files:
            sha, role = digest(data), role_for(rel)
            if rel in previous:
                if previous[rel] != (role, sha):
                    raise ModelDataError(f"Conflicting pin: {rid}/{rel}")
                existing += 1
            else:
                store.pin_input(rid, rel, role, sha)
                new += 1
    return {"run_id": rid, "new_pins": new, "existing_pins": existing, "files": len(files),
            "excluded": len(excluded)}


def verify_run(store, run_id: str) -> dict:
    """Materialize a pinned run from the store alone and re-hash it against its pins."""
    import tempfile
    pins = store.run_inputs(run_id)
    if not pins:
        raise ModelDataError(f"{run_id} has no pinned inputs")
    with tempfile.TemporaryDirectory() as d:
        store.materialize_run(run_id, Path(d))
        bad = [p for p, _, sha, _ in pins if digest((Path(d) / p).read_bytes()) != sha]
    return {"run_id": run_id, "files": len(pins), "mismatched": bad, "result": "MATCH" if not bad else "MISMATCH"}


def pinned_runs(store) -> list[str]:
    return [r[0] for r in store.fetchall("SELECT run_id FROM md_model_runs WHERE run_id LIKE 'NHL_V11_RESEARCH_%' "
                                         "ORDER BY run_id")]


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m gambling.modeldata.nhl_runs", description=__doc__.split("\n")[0])
    ap.add_argument("--db", required=True, help="SQLite file (use a copy until the single-writer steps are done)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pn = sub.add_parser("pin", help="pin one archived NHL run folder")
    pn.add_argument("path")
    pn.add_argument("--date", required=True, help="slate date of the run, YYYY-MM-DD")
    pn.add_argument("--label", default="")
    pn.add_argument("--dry-run", action="store_true", help="list what would be pinned and excluded; no database access")
    pv = sub.add_parser("verify", help="re-hash pinned runs from the database alone")
    pv.add_argument("run_ids", nargs="*")
    a = ap.parse_args(argv)
    if a.cmd == "pin" and a.dry_run:
        print(json.dumps(dry_run(Path(a.path), a.date), indent=2))
        return 0
    store = open_store(Path(a.db), migrate=False)
    try:
        if a.cmd == "pin":
            print(json.dumps(pin_run(store, Path(a.path), a.date, a.label), indent=2))
            return 0
        ids = a.run_ids or pinned_runs(store)
        reports = [verify_run(store, i) for i in ids]
        print(json.dumps(reports, indent=2))
        return 0 if ids and all(r["result"] == "MATCH" for r in reports) else 1
    finally:
        store.con.close()


if __name__ == "__main__":
    sys.exit(main())
