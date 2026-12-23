"""Model-only exchange view of a sealed NFL run (C23; PR #73 privacy-boundary and database-only-reproduction records).

A sealed NFL run folder mixes model output with the user's account context: ``betsheet_v1.csv`` carries cash P&L,
open exposure and bet status columns, ``manifest.json`` an ``accounts`` block and private paths, and
``inputs/context/`` the account and look-back files. The shared model-data store must hold none of that
(docs/model-data/README.md). This module builds a separate, hashed, manifest-declared view of the run that holds
everything needed to reproduce the run's model output from the store alone, and nothing else:

* allowlisted files only (scorer inputs, the frozen scorer's own sheets, features and model inputs, the core bet
  sheet, the archived registry decision); everything else is listed as withheld with the reason;
* ``betsheet_v1_model_only.csv``: the NFL v1 record without the 15 account fields (``MODEL_ONLY_V1_COLUMNS``, the
  same 93 fields as the research comparator's NFL_V1_MODEL_ONLY profile);
* ``manifest_model_only.json``: the run's own manifest minus account, path and previous-run blocks, plus the lineage
  of the original sealed archive (its SHA-256) and of every exported file. It never claims the original seal;
* a fail-closed content guard (allowlisted CSV headers, then the shared NHL account scan on every file) that refuses
  the whole view if anything account-like is left.

The original sealed run folder is never touched. ``pin_model_only_run`` pins the view in the store as a LIVE run
(``NFL_LIVE_MO_<run id>_<week>``) and ``prove_model_only_run`` materializes it from the store and re-runs the frozen
scorer plus the full semantic comparison on it.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
import tempfile
from pathlib import Path
from typing import Optional

from gambling.betsheets import contract as c
from gambling.scoring.sheet import COLUMNS as CORE_COLUMNS

from .store import ModelDataError

ACTOR = "nfl-model-only-exchange"
VIEW = "gambling.modeldata.nfl_exchange/1"
ACCOUNT_V1_FIELDS = tuple(f for f in c.NFL_V1_COLUMNS if f.startswith(("cash_", "open_exposure_", "nfl_cash_"))) + (
    "adjusted_kelly_exposure_status", "nfl_bet_status")
MODEL_ONLY_V1_COLUMNS = tuple(f for f in c.NFL_V1_COLUMNS
                              if f not in ACCOUNT_V1_FIELDS and f not in c.NFL_DISPLAY_FIELDS)
# file -> role in the store; inputs first. Optional files are pinned when the run has them.
REQUIRED = {"inputs/board.json": "INPUT", "inputs/board_capture.csv": "INPUT", "inputs/games_snapshot.csv": "INPUT",
            "betsheet.csv": "EXPECTED_OUTPUT", "dual_model_bet_sheet.csv": "EXPECTED_OUTPUT",
            "dual_model_bet_sheet_frozen_asof_fallback.csv": "EXPECTED_OUTPUT"}
OPTIONAL = {"inputs/nfelo_games.csv": "INPUT", "inputs/nfelo_source.json": "INPUT",
            "inputs/context/registry_roles.json": "INPUT",
            "features_slate_boundary.csv": "EXPECTED_OUTPUT", "features_frozen_asof_fallback.csv": "EXPECTED_OUTPUT",
            "model_inputs_slate_boundary.csv": "EXPECTED_OUTPUT",
            "model_inputs_frozen_asof_fallback.csv": "EXPECTED_OUTPUT"}
GENERATED = {"betsheet_v1_model_only.csv": "EXPECTED_OUTPUT", "manifest_model_only.json": "MANIFEST"}
WITHHELD = {"betsheet_v1.csv": "account columns (cash, exposure, bet status); exported as betsheet_v1_model_only.csv",
            "betsheet_v1.json": "account columns", "betsheet_v1.xlsx": "account columns (workbook not scanned)",
            "betsheet_v1_positive_ev.csv": "account columns", "manifest.json": "accounts block and private paths; "
            "exported as manifest_model_only.json", "inputs/context/accounts.json": "account data",
            "inputs/context/accounts_tickets.csv": "account data", "inputs/context/lookback.json": "account cash",
            "inputs/context/lookback_tickets.csv": "account cash",
            "inputs/context/previous_positive_ev.csv": "account columns",
            "inputs/context/previous_run.json": "private path; exported with the previous run id only",
            "master_betsheet_pos_ev.csv": "account columns",
            "master_betsheet_pos_ev.html": "account columns", "master_betsheet_pos_ev.xlsx": "account columns",
            "betsheet.xlsx": "workbook (not scanned); betsheet.csv carries the same rows",
            "backfill.json": "may embed account context", "run_archive.json": "indexes withheld private files; "
            "its SHA-256 is recorded as lineage"}
MANIFEST_DROP = ("accounts", "authority_source", "previous_run", "archive_context")
DENY_TOKENS = ("cash", "exposure", "bet_status", "stake", "risk", "ticket", "account", "wager", "pnl", "balance",
               "bovada_reference", "placed_utc")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _csv_bytes(rows: list[dict], fields) -> bytes:
    out = io.StringIO(newline="")
    w = csv.DictWriter(out, fieldnames=list(fields), lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode("utf-8")


def _strip_paths(obj):
    """Drop every ``path`` value (private machine paths); keep hashes, times and ids."""
    if isinstance(obj, dict):
        return {k: _strip_paths(v) for k, v in obj.items() if k != "path"}
    if isinstance(obj, list):
        return [_strip_paths(v) for v in obj]
    return obj


def model_manifest(manifest: dict, archive_sha256: str, files: dict) -> dict:
    m = _strip_paths({k: copy.deepcopy(v) for k, v in manifest.items() if k not in MANIFEST_DROP})
    m["model_only_view"] = {
        "view": VIEW, "derived_from_run": manifest.get("run_id"), "original_archive_sha256": archive_sha256,
        "seal": "NOT_THE_ORIGINAL_SEAL: this is a derived model-only view of an INTACT sealed run; the original "
                "archive stays private on the operator's machine",
        "files": files, "withheld": [{"file": k, "reason": v} for k, v in sorted(WITHHELD.items())],
        "removed_v1_fields": list(ACCOUNT_V1_FIELDS)}
    return m


# exact model-authority names that contain an account-like word but carry the registry decision (PR #79
# verification: an exact allowlist, so "cash_wager_authorized" is still refused)
AUTHORITY_NAMES = frozenset(("release_wager_authorized", "wager_authorized", "wagering_authorized",
                             "release_scoring_authority", "scoring_authority",
                             "qualified_not_wager_authorized"))     # a sheet status used as a count key
# account values that never belong anywhere in the view's bodies (cells, JSON values, raw board text)
BODY_TOKENS = ("bovada_reference", "cash_pnl", "cash_stake", "cash_n_bets", "cash_retro", "open_exposure",
               "risk_cents", "net_pnl_cents", "payout_cents", "actual_cash", "account_balance", "ticket_id")


def _deny(name: str) -> bool:
    n = name.lower()
    return n not in AUTHORITY_NAMES and any(t in n for t in DENY_TOKENS)


def _walk(obj, keys: list, values: list, skip=("model_only_view",)) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in skip:               # the view's own declaration of what it removed
                continue
            keys.append(str(k))
            _walk(v, keys, values, skip)
    elif isinstance(obj, list):
        for v in obj:
            _walk(v, keys, values, skip)
    elif isinstance(obj, str):
        values.append(obj)


def guard(files: dict[str, bytes]) -> list[str]:
    """Problems that make the view unsafe to share; empty means safe. Fail-closed: a known contract file must have
    exactly its allowlisted header; any other CSV header or JSON key with an account word (outside an exact
    authority allowlist) is refused; every body (CSV cells, raw text, JSON values) is scanned for account values and
    private machine paths; workbooks, pages and databases are never part of the view."""
    from gambling.sync.exchange import PRIVATE_PATH
    problems = []
    for name, data in files.items():
        low = name.lower()
        if low.endswith((".xlsx", ".xlsm", ".xls", ".sqlite", ".db", ".html")):
            problems.append(f"{name}: file type not allowed in the model-only view")
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            problems.append(f"{name}: not UTF-8 text")
            continue
        body = text
        if low.endswith(".json"):
            try:
                keys: list = []
                values: list = []
                _walk(json.loads(text), keys, values)
            except ValueError:
                problems.append(f"{name}: unparseable JSON")
                continue
            bad = sorted({k for k in keys if _deny(k)})
            if bad:
                problems.append(f"{name}: account-like JSON key(s) {bad[:3]}")
            body = "\n".join(keys + values)
        elif low.endswith(".csv"):
            header = next(csv.reader(io.StringIO(text.split("\n", 1)[0])), [])
            if name == "betsheet_v1_model_only.csv" and tuple(header) != MODEL_ONLY_V1_COLUMNS:
                problems.append(f"{name}: header is not the model-only allowlist")
            if name == "betsheet.csv" and not set(header) <= set(CORE_COLUMNS):
                problems.append(f"{name}: columns outside the core contract")
            bad = [h for h in header if _deny(h) or h in ACCOUNT_V1_FIELDS]
            if bad:
                problems.append(f"{name}: account-like column(s) {bad[:3]}")
        if PRIVATE_PATH.search(body):
            problems.append(f"{name}: private machine path")
        found = sorted({t for t in BODY_TOKENS if t in body.lower()})
        if found:
            problems.append(f"{name}: account value marker(s) {found[:3]}")
    return problems


def build_view(run_dir: Path) -> dict:
    """{files: {path: bytes}, roles, manifest, archive_sha256}; refuses a run that is not INTACT."""
    from gambling.accounts.sheet_links import evidence_status
    from gambling.pipeline import run_archive
    run_dir = Path(run_dir)
    status = evidence_status(run_dir)
    if status != "INTACT":
        raise ModelDataError(f"{run_dir.name}: run evidence is {status}; only INTACT sealed runs are exported")
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("sport") != "NFL":
        raise ModelDataError(f"{run_dir} is not an NFL run")
    files, roles = {}, {}
    for name, role in list(REQUIRED.items()) + list(OPTIONAL.items()):
        p = run_dir / name
        if p.is_file():
            data = p.read_bytes()
            if name == "inputs/nfelo_source.json":      # provenance record: keep url, commit, hash; drop local path
                data = json.dumps(_strip_paths(json.loads(data)), indent=2, sort_keys=True).encode("utf-8")
            files[name], roles[name] = data, role
        elif name in REQUIRED or name in (manifest.get("model_inputs") or {}):
            raise ModelDataError(f"{run_dir.name}: required file missing: {name}")      # recorded, so required
    prev = run_dir / "inputs" / "context" / "previous_run.json"
    if prev.is_file():          # the previous run by name only (the original holds a private path)
        ref = json.loads(prev.read_text(encoding="utf-8")).get("run_dir")
        files["inputs/context/previous_run.json"] = json.dumps(
            {"run_id": ref.replace("\\", "/").rstrip("/").split("/")[-1] if ref else None}, sort_keys=True).encode()
        roles["inputs/context/previous_run.json"] = "INPUT"
    raw = sorted((run_dir / "inputs").glob("board_raw.*"))
    if raw:
        files[f"inputs/{raw[0].name}"], roles[f"inputs/{raw[0].name}"] = raw[0].read_bytes(), "INPUT"
    with open(run_dir / "betsheet_v1.csv", newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        unknown = [h for h in rd.fieldnames or [] if h not in c.NFL_V1_COLUMNS]
        if unknown:
            raise ModelDataError(f"betsheet_v1.csv has columns outside the NFL contract: {unknown[:5]}")
        v1 = list(rd)
    files["betsheet_v1_model_only.csv"] = _csv_bytes(v1, MODEL_ONLY_V1_COLUMNS)
    roles["betsheet_v1_model_only.csv"] = GENERATED["betsheet_v1_model_only.csv"]
    archive_sha = digest((run_dir / run_archive.ARCHIVE_INDEX).read_bytes())
    sealed = {f["path"]: f["sha256"] for f in json.loads(
        (run_dir / run_archive.ARCHIVE_INDEX).read_text(encoding="utf-8"))["files"]}
    lineage = {n: {"sha256": digest(b), "original_sealed_sha256": sealed.get(n),
                   "derived": sealed.get(n) != digest(b)} for n, b in sorted(files.items())}
    m = model_manifest(manifest, archive_sha, lineage)
    files["manifest_model_only.json"] = json.dumps(m, indent=2, sort_keys=True).encode("utf-8")
    roles["manifest_model_only.json"] = "MANIFEST"
    problems = guard(files)
    if problems:
        raise ModelDataError("model-only view refused: " + "; ".join(problems))
    return {"files": files, "roles": roles, "manifest": m, "archive_sha256": archive_sha,
            "run_id": f"NFL_LIVE_MO_{manifest['run_id']}_{manifest['slate_date']}"}


def write_view(run_dir: Path, out_dir: Path) -> dict:
    """Write the view to ``out_dir`` (never inside the run folder) with an index of SHA-256s."""
    out_dir = Path(out_dir)
    if Path(run_dir).resolve() in out_dir.resolve().parents or out_dir.resolve() == Path(run_dir).resolve():
        raise ModelDataError("the model-only view is never written into the sealed run folder")
    v = build_view(run_dir)
    for name, data in v["files"].items():
        p = out_dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    index = {n: digest(b) for n, b in sorted(v["files"].items())}
    (out_dir / "MODEL_ONLY_INDEX.json").write_text(json.dumps(
        {"view": VIEW, "run_id": v["run_id"], "original_archive_sha256": v["archive_sha256"], "files": index},
        indent=2, sort_keys=True), encoding="utf-8")
    return {"run_id": v["run_id"], "dir": str(out_dir), "files": index}


def pin_model_only_run(store, run_dir: Path) -> dict:
    """Pin the model-only view as a LIVE run with its releases. Idempotent; conflicting bytes are refused."""
    from gambling.pipeline.nfl import SHEET_RELEASES
    v = build_view(run_dir)
    rid, m = v["run_id"], v["manifest"]
    new = existing = 0
    with store.tx():
        for name, data in v["files"].items():
            if not store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256=?", (digest(data),)):
                store.register_source(data, name, "MODEL_INTERNAL",
                                      f"NFL model-only view {rid}: {name} (archive {v['archive_sha256']})", ACTOR)
        scorer = {"pipeline": m["pipeline"], "week": m["week"], "code_commit": m.get("code_commit"),
                  "view": VIEW, "original_archive_sha256": v["archive_sha256"], "production_authority": False}
        if not store.fetchone("SELECT run_id FROM md_model_runs WHERE run_id=?", (rid,)):
            store.register_run(rid, "LIVE", SHEET_RELEASES, m.get("environment") or {}, scorer, sport="NFL",
                               input_cutoff_utc=m["inputs"]["capture_quotes_csv"].get("quote_as_of_utc_max"),
                               notes="Model-only view of a sealed NFL run (no account data)")
        previous = {p: (role, sha) for p, role, sha, _ in store.run_inputs(rid)}
        for name, data in v["files"].items():
            want = (v["roles"][name], digest(data))
            if name in previous:
                if previous[name] != want:
                    raise ModelDataError(f"Conflicting pin: {rid}/{name}")
                existing += 1
            else:
                store.pin_input(rid, name, *want)
                new += 1
    return {"run_id": rid, "new_pins": new, "existing_pins": existing, "files": len(v["files"]),
            "original_archive_sha256": v["archive_sha256"]}


def prove_model_only_run(store, run_id: str) -> dict:
    """Materialize the pinned view from the store alone and reproduce the run's model output from it: scorer sheets,
    stored features and model inputs (all required), the 53-field core sheet, the 93-field v1 model-only record and
    ``new_vs_previous`` against the previous run's pinned view (PR #79 verification)."""
    from gambling.pipeline.nfl_archive import reproduce_nfl_run
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d) / "materialized"
        store.materialize_run(run_id, tmp)
        m = json.loads((tmp / "manifest_model_only.json").read_text(encoding="utf-8"))
        work = Path(d) / str(m["model_only_view"]["derived_from_run"])
        tmp.rename(work)
        bad = [n for n, f in m["model_only_view"]["files"].items()
               if not (work / n).is_file() or digest((work / n).read_bytes()) != f["sha256"]]
        prev_file = work / "inputs" / "context" / "previous_run.json"
        prev_id = json.loads(prev_file.read_text(encoding="utf-8")).get("run_id") if prev_file.is_file() else None
        prev_pinned = None
        if prev_id:
            prev_pinned = f"NFL_LIVE_MO_{prev_id}_{m['slate_date']}"
            if store.fetchone("SELECT run_id FROM md_model_runs WHERE run_id=?", (prev_pinned,)):
                store.materialize_run(prev_pinned, Path(d) / prev_id)
            else:
                prev_pinned = f"NOT_PINNED: {prev_pinned}"
        (work / "manifest.json").write_text(json.dumps(m), encoding="utf-8")
        rep = reproduce_nfl_run(work)
    not_stored = sorted(k for k, v in (rep.get("checks") or {}).items() if v == "NOT_STORED")
    ok = (not bad and not not_stored and rep.get("result") == "REPRODUCED"
          and (rep.get("semantic") or {}).get("status") == "EXACT"
          and (rep.get("v1_model_only") or {}).get("status") == "EXACT"
          and (rep.get("previous") or {}).get("status") in ("EXACT", "NO_PREVIOUS_RUN_CONTEXT"))
    return {"run_id": run_id, "result": "REPRODUCED_FROM_STORE" if ok else "NOT_REPRODUCED_FROM_STORE",
            "pinned_hashes_verified": not bad, "hash_failures": bad, "not_stored": not_stored,
            "inputs": rep.get("inputs"), "checks": rep.get("checks"), "semantic": rep.get("semantic"),
            "v1_model_only": rep.get("v1_model_only"), "previous": rep.get("previous"),
            "previous_view": prev_pinned, "authority_source": rep.get("authority_source"),
            "note": "database-only reproduction of the model output; the private archive seal is certified separately "
                    "on the operator's machine (reproduce on the original folder)"}


def inventory_store(store) -> dict:
    """Which pinned NFL files in the store carry account data (counts only, no values) - PR #73 C23 private check."""
    rows = store.fetchall("SELECT r.run_id, i.stage_path, i.source_sha256 FROM md_run_inputs i JOIN md_model_runs r "
                          "ON r.run_id = i.run_id WHERE r.sport = 'NFL'")
    affected: dict = {}
    for run_id, path, sha in rows:
        data = store.read_source(sha)
        problems = guard({path: data}) if path.endswith((".csv", ".json")) else []
        if path.endswith(".csv") and path != "betsheet_v1_model_only.csv":
            rd = csv.DictReader(io.StringIO(data.decode("utf-8", "replace")))
            cols = [h for h in (rd.fieldnames or []) if h in ACCOUNT_V1_FIELDS]
            filled = sum(1 for r in rd if any(r.get(h) not in (None, "", "None") for h in cols)) if cols else 0
            if filled:
                problems.append(f"{filled} rows with filled account fields")
        if path.endswith("manifest.json"):
            try:
                acc = json.loads(data).get("accounts")
            except ValueError:
                acc = None
            if acc:
                problems.append("manifest accounts block present")
        if problems:
            affected.setdefault(run_id, []).append({"stage_path": path, "sha256": sha, "findings": problems})
    return {"nfl_pins": len(rows), "affected_runs": sorted(affected), "affected_pins": sum(map(len, affected.values())),
            "detail": affected, "values_reported": False,
            "remediation": "restrict sharing of the listed objects and any backup containing them pending owner "
                           "decision; historical bytes are not deleted or rewritten"}


__all__ = ["ACCOUNT_V1_FIELDS", "MODEL_ONLY_V1_COLUMNS", "build_view", "guard", "inventory_store",
           "pin_model_only_run", "prove_model_only_run", "write_view"]
