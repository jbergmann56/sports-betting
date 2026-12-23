"""NHL data gate: pin an archived V11 run folder (inputs, outputs, receipts) in the model-data store.

NHL V11 run folders carry no archive seal, so this module hashes every file itself. Each folder is pinned as one
``RESEARCH`` run against ``NHL_V11_BETSHEET_AUTHORITY_20261128`` (a CHALLENGER with no scoring or wagering authority,
migration 0015). Account data is never imported. A file is left out, and only its relative path and the reason are listed in the
pinned ``PIN_MANIFEST.json``, when (1) its name contains an account word (``actual``, ``account``, ``ledger``, ``pnl``,
``wager``, ``ticket``, ``bankroll``, ``balance``), (2) it is a CSV with an account column (checked per column; ``authorized_stake_usd`` and ``paper_*`` are model columns), or (3) it is a
SQLite file that is not a V11 research-state ``nhl.sqlite`` (exactly the ``v11_state`` tables, no others), (4) it is a
spreadsheet workbook (never scanned, always left out), or (5) it is JSON with an account-named key whose value is not a
SHA-256 hex digest, a boolean, null, a zero ``authorized_*`` amount (number or numeric string), or an http(s) URL under
a key naming a link or URL (unparseable JSON is left out too), or (6) it is
HTML, NDJSON/JSONL, text, log, Markdown or TSV that mentions actual P&L, an actual ledger, or a ticket, wager or
transaction id (rendered betsheets and workbook dumps carry account aggregates as plain text). Review ``pin --dry-run``
before pinning a new kind of folder.

``pin-recovered`` imports a ChatGPT recovery bundle (``SHA256SUMS.txt`` + ``RUN_INDEX.json``): every file is checked
against the sums first, then each indexed run is pinned with a model-only projection of its score ledger (account
columns dropped and named in the manifest, source hash recorded), its recovered receipt and recovery manifest, and the
results history it used. Runs are labelled ``RECOVERED_NOT_ORIGINAL`` with their evidence tier. Nothing is replayed.

Pinning is idempotent. The run id contains a digest of the folder's (path, SHA-256) list, so changed bytes make a new
run id and a pinned run is never overwritten. Always run against a copy of ``gambling.sqlite`` first.
"""
from __future__ import annotations

import argparse
import csv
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
INPUT_DIRS = {"paste_intake", "intake", "state_snapshot", "asof", "historical"}
WORKBOOK_SUFFIXES = (".xlsx", ".xlsm", ".xls", ".xlsb", ".ods")
MODEL_COLUMN_ALLOW = {"authorized_stake_usd"}
HEX64 = re.compile(r"^[0-9a-f]{64}$")
URL = re.compile(r"^https?://[^\s]+$")
# Display and log text (rendered betsheets, workbook dumps) can carry actual P&L outside any CSV/JSON field.
TEXT_SUFFIXES = (".html", ".htm", ".ndjson", ".jsonl", ".txt", ".log", ".md", ".tsv")
TEXT_ACCOUNT = re.compile(rb"actual[ _-]?(?:segment|pnl|p&l|cash|\$/bet|bets\b|ledger(?!_unchanged))"
                          rb"|ticket[ _-]?(?:id|number|no)\b|wager[ _-]?id|transaction[ _-]?id|stake[ _-]?usd", re.I)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def account_reason(rel: str, data: bytes) -> Optional[str]:
    """Why a file must not be pinned, or None. Fail-closed on name, CSV header and SQLite tables."""
    name = Path(rel).name.lower()
    word = next((w for w in ACCOUNT_WORDS if w in name), None)
    if word:
        return f"name contains '{word}'"
    if name.endswith(".csv"):
        header = data.split(b"\n", 1)[0].decode("utf-8-sig", "replace")
        # Column by column: a substring match on the whole line would reject model ledgers for their
        # zero ``authorized_stake_usd`` column.
        col = next((c.strip() for c in next(csv.reader([header]), []) if is_account_column(c)), None)
        if col:
            return f"CSV header has an account column ('{col}')"
    if name.endswith((".sqlite", ".sqlite3", ".db")):
        return _sqlite_reason(name, data)
    if name.endswith(WORKBOOK_SUFFIXES):
        return "spreadsheet workbook (not scanned)"
    if name.endswith(".json"):
        return _json_reason(data)
    if name.endswith(TEXT_SUFFIXES):
        m = TEXT_ACCOUNT.search(data)
        if m:
            return f"text mentions account data ('{m.group(0).decode('utf-8', 'replace')}')"
    return None


def is_account_column(col: str) -> bool:
    c = col.strip().lower()
    if c in MODEL_COLUMN_ALLOW or c.startswith("paper_"):
        return False
    return any(w in c for w in ACCOUNT_COLUMNS + ACCOUNT_WORDS)


def _is_zero(v) -> bool:
    if isinstance(v, bool):
        return False
    try:
        return float(v) == 0
    except (TypeError, ValueError):
        return False


def _json_reason(data: bytes) -> Optional[str]:
    try:
        obj = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return "unparseable JSON"

    def safe(key, v):
        if v is None or isinstance(v, bool) or (isinstance(v, str) and HEX64.match(v)):
            return True
        if key.lower().startswith("authorized") and _is_zero(v):
            return True
        if isinstance(v, str) and any(t in key.lower() for t in ("link", "url")) and URL.match(v):
            return True  # public page link (e.g. NHL API ``ticketsLink``), not an account record
        return isinstance(v, dict) and all(safe(k, x) for k, x in v.items())

    stack = [obj]
    while stack:
        o = stack.pop()
        if isinstance(o, dict):
            for k, v in o.items():
                if any(w in str(k).lower() for w in ACCOUNT_COLUMNS + ACCOUNT_WORDS) and not safe(str(k), v):
                    return f"JSON key '{k}' holds account-like data"
                stack.append(v)
        elif isinstance(o, list):
            stack.extend(o)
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


def project_model_columns(data: bytes) -> tuple[bytes, list[str]]:
    """Drop account columns from a CSV. Returns (projected bytes, dropped column names). Re-checks the result."""
    import csv
    import io
    text = data.decode("utf-8")
    rows = list(csv.reader(io.StringIO(text, newline="")))
    if not rows:
        raise ModelDataError("empty CSV")
    keep = [i for i, c in enumerate(rows[0]) if not is_account_column(c)]
    dropped = [c for c in rows[0] if is_account_column(c)]
    out = io.StringIO(newline="")
    w = csv.writer(out, lineterminator="\n")
    for r in rows:
        w.writerow([r[i] if i < len(r) else "" for i in keep])
    projected = out.getvalue().encode("utf-8")
    if any(is_account_column(c) for c in [rows[0][i] for i in keep]):
        raise ModelDataError("projection left an account column")
    return projected, dropped


def verify_bundle(bundle: Path) -> dict:
    """Check every file listed in SHA256SUMS.txt. Raises on any missing or mismatched file."""
    bundle = Path(bundle)
    sums = {}
    for line in (bundle / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, rel = line.split("  ", 1)
            sums[rel] = h
    bad = []
    for rel, h in sums.items():
        p = bundle / rel
        if p.is_symlink() or not p.is_file() or digest(p.read_bytes()) != h:
            bad.append(rel)
    if bad:
        raise ModelDataError(f"bundle files missing or not matching SHA256SUMS.txt: {bad[:5]}")
    return sums


def recovered_files(bundle: Path, entry: dict) -> tuple[list[tuple[str, bytes]], dict]:
    """Files to pin for one recovered run, plus manifest notes. Account data never enters the list."""
    bundle = Path(bundle)
    files, notes = [], {}
    src = (bundle / entry["score_path"]).read_bytes()
    if digest(src) != entry["score_sha256"]:
        raise ModelDataError(f"{entry['run_id']}: score ledger does not match RUN_INDEX")
    proj, dropped = project_model_columns(src)
    files.append(("run/scored/all_scored.model_only.csv", proj))
    notes["score_source"] = {"path": entry["score_path"], "sha256": entry["score_sha256"],
                             "evidence": entry.get("score_evidence"), "dropped_account_columns": dropped}
    run_dir = Path(entry["score_path"]).parts[:2]
    for name in ("daily_receipt.recovered.json", "RECOVERY_MANIFEST.json"):
        rel = "/".join(run_dir) + "/" + name
        p = bundle / rel
        if p.is_file():
            data = p.read_bytes()
            reason = account_reason(name, data)
            if reason:
                raise ModelDataError(f"{rel}: {reason}")
            files.append((name, data))
    hist = entry.get("history_path")
    if hist:
        data = (bundle / hist).read_bytes()
        if entry.get("history_sha256") and digest(data) != entry["history_sha256"]:
            raise ModelDataError(f"{entry['run_id']}: history file does not match RUN_INDEX")
        reason = account_reason("results.csv", data)
        if reason:
            raise ModelDataError(f"{hist}: {reason}")
        files.append(("historical/results.csv", data))
    return files, notes


def pin_recovered(store, bundle: Path, label: str = "ChatGPT recovery bundle") -> list[dict]:
    """Pin every run in a verified recovery bundle as a RESEARCH run labelled RECOVERED_NOT_ORIGINAL."""
    bundle = Path(bundle)
    sums = verify_bundle(bundle)
    index = json.loads((bundle / "RUN_INDEX.json").read_text(encoding="utf-8"))
    entries = index if isinstance(index, list) else index.get("runs", [])
    out = []
    for e in entries:
        files, notes = recovered_files(bundle, e)
        rid = f"NHL_V11_RECOVERED_{e['run_id']}"
        manifest = {"format": "nhl-run-pins/1", "run_id": rid, "run_date": e["slate_date_ct"], "label": label,
                    "release_id": RELEASE_ID, "status": "RECOVERED_NOT_ORIGINAL", "replayable": False,
                    "started_utc": e.get("started_utc") or None, "evidence": e.get("score_evidence"),
                    "missing": e.get("missing"), "bundle_sha256sums": digest((bundle / "SHA256SUMS.txt").read_bytes()),
                    "bundle_files": len(sums), **notes,
                    "files": [{"path": r, "sha256": digest(b), "bytes": len(b)} for r, b in files]}
        files = files + [(MANIFEST_NAME, json.dumps(manifest, indent=2, sort_keys=True).encode())]
        new = existing = 0
        with store.tx():
            for rel, data in files:
                if not store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256=?", (digest(data),)):
                    store.register_source(data, rel, "MODEL_INTERNAL", f"NHL V11 recovered run {rid}: {rel}", ACTOR)
            scorer = {"pipeline": "NHL V11 run recovered by ChatGPT (not original, not replayable)",
                      "production_authority": False, "evidence": e.get("score_evidence")}
            store.register_run(rid, "RESEARCH", [RELEASE_ID], {}, scorer, sport="NHL",
                               input_cutoff_utc=e.get("started_utc") or None,
                               notes=f"RECOVERED_NOT_ORIGINAL; evidence {e.get('score_evidence')}; "
                                     f"started_utc {'recorded' if e.get('started_utc') else 'MISSING'}")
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
        out.append({"run_id": rid, "new_pins": new, "existing_pins": existing, "files": len(files),
                    "evidence": e.get("score_evidence"), "dropped_columns": len(notes["score_source"]["dropped_account_columns"])})
    return out


def pinned_runs(store) -> list[str]:
    return [r[0] for r in store.fetchall("SELECT run_id FROM md_model_runs WHERE run_id LIKE 'NHL_V11_RESEARCH_%' "
                                         "OR run_id LIKE 'NHL_V11_RECOVERED_%' ORDER BY run_id")]


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m gambling.modeldata.nhl_runs", description=__doc__.split("\n")[0])
    ap.add_argument("--db", required=True, help="SQLite file (use a copy until the single-writer steps are done)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pn = sub.add_parser("pin", help="pin one archived NHL run folder")
    pn.add_argument("path")
    pn.add_argument("--date", required=True, help="slate date of the run, YYYY-MM-DD")
    pn.add_argument("--label", default="")
    pn.add_argument("--dry-run", action="store_true", help="list what would be pinned and excluded; no database access")
    pr = sub.add_parser("pin-recovered", help="pin a ChatGPT recovery bundle (SHA256SUMS.txt + RUN_INDEX.json)")
    pr.add_argument("bundle")
    pr.add_argument("--dry-run", action="store_true", help="verify the bundle and list what would be pinned")
    pv = sub.add_parser("verify", help="re-hash pinned runs from the database alone")
    pv.add_argument("run_ids", nargs="*")
    a = ap.parse_args(argv)
    if a.cmd == "pin-recovered" and a.dry_run:
        b = Path(a.bundle)
        sums = verify_bundle(b)
        idx = json.loads((b / "RUN_INDEX.json").read_text(encoding="utf-8"))
        rep = []
        for e in (idx if isinstance(idx, list) else idx.get("runs", [])):
            files, notes = recovered_files(b, e)
            rep.append({"run_id": f"NHL_V11_RECOVERED_{e['run_id']}", "evidence": e.get("score_evidence"),
                        "pinned": [r for r, _ in files],
                        "dropped_account_columns": notes["score_source"]["dropped_account_columns"]})
        print(json.dumps({"bundle_files_verified": len(sums), "runs": rep}, indent=2))
        return 0
    if a.cmd == "pin" and a.dry_run:
        print(json.dumps(dry_run(Path(a.path), a.date), indent=2))
        return 0
    store = open_store(Path(a.db), migrate=False)
    try:
        if a.cmd == "pin-recovered":
            print(json.dumps(pin_recovered(store, Path(a.bundle)), indent=2))
            return 0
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
