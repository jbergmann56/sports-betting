"""Package exchange between ChatGPT, Claude and the PC importer (S3; revised migration plan, Exchange workflow).

One writer, two channels. Assistants never write a working database: they drop a package in
``<exchange>/inbox/<package_id>/``; the importer on the PC applies it to ``gambling.sqlite`` with the
existing reviewed-manifest importer (``gambling.modeldata.sync_sources``) and writes a receipt to
``<exchange>/receipts/<package_id>.receipt.json``. ``push`` writes a consistent snapshot of
``gambling.sqlite`` plus a catalog to ``<exchange>/outbox/<UTC>/`` for the assistants to read.

Rules
* Packages are never edited, moved or deleted. Receipts and snapshots are never overwritten.
* New dataset versions stay STAGED; nothing here publishes, promotes or changes a release role.
* An identical package (same content under any id) adds nothing and is receipted ``DUPLICATE``.
  Different bytes under an existing dataset label, a reused package id with different content, or a
  failed checksum are ``QUARANTINED``: nothing is written and the receipt says why.
* Missing files are ``MISSING_DEPENDENCIES`` and are retried on the next pull.
* Account data has its own channel: no package may carry cash fields (``sync_sources`` refuses them)
  and ``push`` refuses a database that holds account tables. ``accounts.sqlite`` never enters the outbox.

Package manifest: the ``modeldata-dataset-sync/1`` plan that ``sync_sources`` reads, plus
``package_id``, ``source_system`` (chatgpt | claude | user), ``created_utc`` and optional
``release_ids`` and ``notes``.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

PACKAGE_FORMAT = "modeldata-dataset-sync/1"
TOOL = "gambling.sync.exchange/1"
SOURCE_SYSTEMS = ("chatgpt", "claude", "user")
FINAL = ("IMPORTED", "DUPLICATE", "QUARANTINED")
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,120}$")
ACCOUNT_TABLES = ("raw_transactions", "export_runs", "c_wagers", "c_raw_tickets")


class ExchangeError(ValueError):
    pass


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def layout(exchange: Path) -> dict:
    exchange = Path(exchange)
    return {"inbox": exchange / "inbox", "receipts": exchange / "receipts", "outbox": exchange / "outbox"}


def init_exchange(exchange: Path) -> dict:
    """Create inbox/, receipts/ and outbox/ (idempotent)."""
    dirs = layout(exchange)
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)
    return {k: str(v) for k, v in dirs.items()}


# ------------------------------------------------------------------ packages
def load_package(package_dir: Path) -> tuple[dict, str]:
    """Validate a package manifest; return (plan, manifest SHA-256)."""
    from gambling.modeldata import sync_sources

    package_dir = Path(package_dir)
    path = package_dir / "manifest.json"
    if not path.is_file():
        raise ExchangeError(f"{package_dir.name}: manifest.json missing")
    raw = path.read_bytes()
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ExchangeError(f"{package_dir.name}: manifest is not JSON: {exc}") from exc
    if manifest.get("format") != PACKAGE_FORMAT:
        raise ExchangeError(f"{package_dir.name}: format must be {PACKAGE_FORMAT}")
    pid = manifest.get("package_id")
    if not isinstance(pid, str) or not _ID.match(pid) or pid != package_dir.name:
        raise ExchangeError(f"{package_dir.name}: package_id must match the folder name")
    if manifest.get("source_system") not in SOURCE_SYSTEMS:
        raise ExchangeError(f"{pid}: source_system must be one of {SOURCE_SYSTEMS}")
    try:
        datetime.fromisoformat(str(manifest.get("created_utc")).replace("Z", "+00:00"))
    except ValueError as exc:
        raise ExchangeError(f"{pid}: created_utc is not an ISO timestamp") from exc
    if not manifest.get("datasets"):
        raise ExchangeError(f"{pid}: no datasets")
    try:
        plan = sync_sources.load_plan(path)
    except (ValueError, KeyError) as exc:
        raise ExchangeError(f"{pid}: {exc}") from exc
    return plan, _sha(raw)


def verify_package(package_dir: Path) -> dict:
    """Manifest and checksums only; reads no database."""
    from gambling.modeldata import sync_sources

    package_dir = Path(package_dir)
    try:
        plan, manifest_sha = load_package(package_dir)
    except ExchangeError as exc:
        return {"package_id": package_dir.name, "ok": False, "errors": [str(exc)]}
    payloads, missing, conflicts = sync_sources.preflight(plan, package_dir)
    return {"package_id": package_dir.name, "ok": not missing and not conflicts, "manifest_sha256": manifest_sha,
            "source_system": plan.get("source_system"), "datasets": len(plan["datasets"]),
            "checksum_verified": [i["sha256"] for i, _ in payloads], "missing": missing, "conflicts": conflicts}


def _receipt_path(exchange: Path, package_id: str) -> Path:
    return layout(exchange)["receipts"] / f"{package_id}.receipt.json"


def _receipts_for(exchange: Path, package_id: str) -> list[dict]:
    d = layout(exchange)["receipts"]
    out = []
    for p in sorted(d.glob(f"{package_id}.receipt*.json")):
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            continue
    return out


def _write_receipt(exchange: Path, receipt: dict) -> Path:
    """Receipts are append-only: a retry gets a numbered file, nothing is overwritten."""
    base = _receipt_path(exchange, receipt["package_id"])
    path, n = base, 1
    while path.exists():
        n += 1
        path = base.with_name(f"{receipt['package_id']}.receipt.{n}.json")
    base.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(receipt, indent=2, default=str) + "\n", encoding="utf-8")
    return path


def _counts(store) -> dict:
    return {t: int(store.fetchone(f"SELECT COUNT(*) FROM {t}")[0])
            for t in ("md_source_files", "md_dataset_versions", "md_dataset_rows")}


def _authority(store) -> str:
    rows = store.fetchall("SELECT * FROM model_release_status ORDER BY 1")
    return _sha(json.dumps(rows, default=str).encode("utf-8"))


def _import_one(exchange: Path, package_dir: Path, db: Path, apply: bool, actor: str) -> dict:
    from gambling.modeldata import sync_sources
    from gambling.modeldata.store import Store, open_store

    pid = package_dir.name
    receipt = {"tool": TOOL, "package_id": pid, "checked_utc": _utc(), "database": str(db), "applied": False,
               "new": [], "duplicates": [], "missing_dependencies": [], "conflicts": [], "checksum_verified": [],
               "model_promotion": False, "authority_changes": "none"}
    try:
        plan, manifest_sha = load_package(package_dir)
    except ExchangeError as exc:
        receipt.update(status="QUARANTINED", conflicts=[{"reason": str(exc)}])
        return receipt
    receipt.update(manifest_sha256=manifest_sha, source_system=plan["source_system"],
                   created_utc=plan["created_utc"], release_ids=plan.get("release_ids", []),
                   datasets=[{"dataset": i["dataset"], "label": i["label"], "sha256": i["sha256"]}
                             for i in plan["datasets"]])
    earlier = [r for r in _receipts_for(exchange, pid) if r.get("manifest_sha256")]
    if any(r["manifest_sha256"] != manifest_sha for r in earlier):
        receipt.update(status="QUARANTINED",
                       conflicts=[{"reason": "package id reused with different manifest content"}])
        return receipt
    payloads, missing, conflicts = sync_sources.preflight(plan, package_dir)
    receipt.update(missing_dependencies=missing, conflicts=list(conflicts),
                   checksum_verified=[i["sha256"] for i, _ in payloads])
    with closing(sqlite3.connect(Path(db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        before = sync_sources.status(Store(con), plan)
    receipt["before"] = before
    if any(r["status"] == "CONFLICT" for r in before):
        receipt["conflicts"].append({"reason": "different bytes already stored under a dataset label in this package"})
    if receipt["conflicts"]:
        receipt["status"] = "QUARANTINED"
        return receipt
    if missing:
        receipt["status"] = "MISSING_DEPENDENCIES"
        return receipt
    if all(r["status"].startswith("VERIFIED_") for r in before):
        receipt["status"] = "DUPLICATE"
        receipt["duplicates"] = [{"dataset": r["dataset"], "label": r["label"]} for r in before]
        return receipt
    if not apply:
        receipt["status"] = "READY"
        return receipt
    store = open_store(db, migrate=False)
    try:
        counts_before, authority_before = _counts(store), _authority(store)
        try:
            result = sync_sources.apply(store, payloads, actor)
        except (ValueError, RuntimeError, sqlite3.Error) as exc:  # apply is one transaction: nothing written
            receipt.update(status="QUARANTINED", conflicts=[{"reason": str(exc)}])
            return receipt
        receipt.update(applied=True, new=result["new"], duplicates=result["duplicates"],
                       rows_before=counts_before, rows_after=_counts(store),
                       after=sync_sources.status(store, plan))
        if _authority(store) != authority_before:
            raise ExchangeError("release status changed during import")
        receipt["status"] = "IMPORTED" if result["new"] else "DUPLICATE"
    finally:
        store.con.close()
    return receipt


def pull(exchange: Path, db: Path, apply: bool = False, actor: str = "exchange-pull") -> dict:
    """Check every inbox package; with ``apply`` import ready ones and write receipts."""
    if not Path(db).is_file():
        raise ExchangeError(f"{db} does not exist")
    dirs = init_exchange(exchange) if apply else {k: str(v) for k, v in layout(exchange).items()}
    inbox = Path(dirs["inbox"])
    results = []
    for package_dir in sorted(p for p in inbox.iterdir() if p.is_dir()) if inbox.is_dir() else []:
        done = [r for r in _receipts_for(exchange, package_dir.name) if r.get("status") in FINAL]
        if done:
            results.append({"package_id": package_dir.name, "status": done[-1]["status"], "skipped": "already receipted"})
            continue
        receipt = _import_one(exchange, package_dir, db, apply, actor)
        if apply and receipt["status"] != "READY":
            receipt["receipt_path"] = str(_write_receipt(exchange, receipt))
        results.append(receipt)
    summary: dict = {}
    for r in results:
        summary[r["status"]] = summary.get(r["status"], 0) + 1
    return {"tool": TOOL, "executed_utc": _utc(), "applied": apply, "summary": summary, "packages": results}


# ------------------------------------------------------------------ outbox
def _refuse_accounts(con: sqlite3.Connection) -> None:
    names = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    found = sorted(names & set(ACCOUNT_TABLES))
    if found:
        raise ExchangeError(f"account tables {found} found: account data never goes to the outbox")


REDACT_TRIGGERS = ("md_run_inputs_no_delete", "md_source_file_chunks_no_delete", "md_source_files_no_delete")
WORKBOOK_SUFFIXES = (".xlsx", ".xlsm", ".xls", ".html", ".htm", ".sqlite", ".db")
# extra header words for non-NFL sheets (NBA full-market workbook: "Actual Attributable P&L ($)", "Actual Wager Count")
EXTRA_ACCOUNT_HEADER_TOKENS = ("p&l", "attributable", "bet status")
_STATUS_ONLY = re.compile(r"^[A-Z_ :;,.()/-]*$")


def _account_header(h: str) -> bool:
    from gambling.modeldata.nfl_exchange import ACCOUNT_V1_FIELDS, _deny
    return _deny(h) or h in ACCOUNT_V1_FIELDS or any(t in h.lower() for t in EXTRA_ACCOUNT_HEADER_TOKENS)


def pin_account_findings(path: str, data: bytes) -> list[str]:
    """Why one pinned LIVE/RESEARCH file must stay out of a shared snapshot (empty = may be shared). Fail-closed:
    the sealed-run context files known to carry account data are withheld by name; workbooks and pages are never
    scanned, so they are withheld; CSV columns and JSON keys with an account word count when any value is filled
    with more than a status label; any private machine path counts."""
    from gambling.modeldata.nfl_exchange import WITHHELD
    low = path.replace("\\", "/").lower()
    if path in WITHHELD:
        return [f"{path}: withheld run-context file ({WITHHELD[path]})"]
    if low.endswith(WORKBOOK_SUFFIXES):
        return [f"{path}: workbook or page (not scanned)"]
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return []                                   # binary model artifact (e.g. a fitted model); no text to leak
    found = []
    if low.endswith(".csv"):
        rd = csv.DictReader(io.StringIO(text))
        cols = [h for h in (rd.fieldnames or []) if h and _account_header(h)]
        if cols:
            filled = sum(1 for r in rd if any((r.get(h) or "").strip() and not _STATUS_ONLY.match((r.get(h) or "").strip())
                                              for h in cols))
            if filled:
                found.append(f"{path}: {filled} rows with filled account column(s) {cols[:3]}")
    elif low.endswith(".json"):
        try:
            obj = json.loads(text)
        except ValueError:
            obj = None
        if obj is not None and _filled_account(obj):
            found.append(f"{path}: JSON with account values")
    if PRIVATE_PATH.search(text):
        found.append(f"{path}: private machine path")
    return found


def inventory_account_pins(con: sqlite3.Connection) -> dict:
    """Account-bearing pins in a snapshot copy, every sport. NFL keeps its own audited check
    (``nfl_exchange.inventory_store``); other sports' LIVE and RESEARCH pins use ``pin_account_findings``.
    GOLDEN_FIXTURE pins are the committed repository fixtures and are left as they are."""
    from gambling.modeldata.nfl_exchange import inventory_store
    from gambling.modeldata.store import Store
    store = Store(con)
    detail = {run: list(items) for run, items in inventory_store(store)["detail"].items()}
    rows = store.fetchall("SELECT r.run_id, i.stage_path, i.source_sha256 FROM md_run_inputs i JOIN md_model_runs r "
                          "ON r.run_id = i.run_id WHERE r.sport <> 'NFL' AND r.run_kind <> 'GOLDEN_FIXTURE'")
    for run_id, path, sha in rows:
        findings = pin_account_findings(path, store.read_source(sha))
        if findings:
            detail.setdefault(run_id, []).append({"stage_path": path, "sha256": sha, "findings": findings})
    return {"affected_runs": sorted(detail), "affected_pins": sum(map(len, detail.values())), "detail": detail}


def redact_account_pins(snapshot: Path) -> list[dict]:
    """Remove model-data pins whose bytes carry account fields from an OUTBOX SNAPSHOT copy (never the live database).

    Owner decision 2026-12-14 (option a): the live store keeps the 22 account-bearing NFL pins written by the F9 daily
    pin (append-only, unchanged); the copy shared with ChatGPT leaves them out. In the snapshot only, the append-only
    delete triggers are lifted for the three tables, the pins and their now-unreferenced bytes are deleted, the
    triggers are restored with their original SQL, and the file is VACUUMed so the bytes are physically gone. The
    snapshot is then rescanned; any account-bearing pin left, or a redacted object still referenced elsewhere, stops
    the push. Since 2026-12-21 the same applies to every sport's LIVE/RESEARCH pins (``inventory_account_pins``): the
    first real snapshot showed NBA daily-run context files (account tickets, look-back cash) passing unscanned."""
    snapshot = Path(snapshot)
    redacted = []
    with closing(sqlite3.connect(str(snapshot))) as con:
        inv = inventory_account_pins(con)
        if not inv["affected_runs"]:
            return []
        targets = [(run, item["stage_path"], item["sha256"], "; ".join(item["findings"]))
                   for run, items in inv["detail"].items() for item in items]
        trig = {n: sql for n, sql in con.execute(
            "SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name IN (?,?,?)", REDACT_TRIGGERS)}
        try:
            con.execute("BEGIN")
            for name in trig:
                con.execute(f"DROP TRIGGER {name}")
            for run, path, sha, why in targets:
                con.execute("DELETE FROM md_run_inputs WHERE run_id=? AND stage_path=? AND source_sha256=?",
                            (run, path, sha))
                redacted.append({"run_id": run, "stage_path": path, "sha256": sha, "reason": why})
            for sha in sorted({t[2] for t in targets}):
                refs = con.execute(
                    "SELECT (SELECT COUNT(*) FROM md_run_inputs WHERE source_sha256=?)"
                    " + (SELECT COUNT(*) FROM md_dataset_versions WHERE source_sha256=?)"
                    " + (SELECT COUNT(*) FROM md_source_files WHERE parent_sha256=?)", (sha, sha, sha)).fetchone()[0]
                if refs:
                    raise ExchangeError(f"account-bearing object {sha[:12]} is still referenced; snapshot not shared")
                con.execute("DELETE FROM md_source_file_chunks WHERE sha256=?", (sha,))
                con.execute("DELETE FROM md_source_files WHERE sha256=?", (sha,))
            for sql in trig.values():
                con.execute(sql)
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
        con.execute("VACUUM")
        left = inventory_account_pins(con)
        if left["affected_runs"]:
            raise ExchangeError(f"redaction incomplete: {left['affected_pins']} account-bearing pins remain")
    return redacted


def write_catalog(store, dest: Path) -> int:
    rows = store.fetchall(
        "SELECT s.sha256, s.original_name, s.bytes, s.sensitivity, s.provenance, s.registered_utc, "
        "v.dataset_id, v.version_id, v.version_label, v.row_count FROM md_source_files s "
        "LEFT JOIN md_dataset_versions v ON v.source_sha256 = s.sha256 ORDER BY s.sha256, v.version_id")
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["sha256", "original_name", "bytes", "sensitivity", "provenance", "registered_utc", "dataset_id",
                "version_id", "version_label", "row_count", "status"])
    for r in rows:
        w.writerow(list(r) + [store.status(r[7]) if r[7] is not None else ""])
    Path(dest).write_text(buf.getvalue(), encoding="utf-8")
    return len(rows)


PRIVATE_PATH = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]|\\\\[^\\\s\"]+\\|/Users/|/home/|/mnt/|/sessions/")
ACCOUNT_VALUE_KEYS = ("four_week_cash_pnl", "ytd_cash_pnl", "four_week_pnl_cents", "ytd_pnl_cents", "nba_cash_4w_bets", "nba_cash_4w_pnl", "nba_cash_ytd_bets", "nba_cash_ytd_pnl",
                      "actual_cash_pnl", "cash_pnl", "cash_stake", "cash_n_bets", "cash_pnl_per_bet",
                      "cash_retro_pnl", "cash_retro_stake", "open_exposure_count", "open_exposure_risk",
                      "bovada_reference", "risk_cents", "net_pnl_cents", "payout_cents", "placed_utc")
# operational columns that hold a private local path or the run manifest: rewritten in the outbox COPY only
PATH_COLUMNS = (("history_imports", "source_path"), ("fetch_runs", "capture_dir"), ("pipeline_runs", "run_dir"))
MANIFEST_DROP = ("accounts", "authority_source", "previous_run", "archive_context")


def _basename(v):
    return v if v is None else str(v).replace("\\", "/").rstrip("/").split("/")[-1]


def _clean_manifest(text: str) -> str:
    def strip(o):
        if isinstance(o, dict):
            return {k: strip(v) for k, v in o.items() if k not in MANIFEST_DROP and k != "path"}
        if isinstance(o, list):
            return [strip(v) for v in o]
        return _basename(o) if isinstance(o, str) and PRIVATE_PATH.search(o) else o
    return json.dumps(strip(json.loads(text)), sort_keys=True)


def redact_operational(snapshot: Path) -> dict:
    """In the outbox COPY only: drop the accounts block and private paths from recorded run manifests, and reduce
    local paths to their final name (PR #79 verification: the whole database is shared, not only model-data pins).
    Append-only update triggers are lifted for these tables in the copy and restored with their original SQL."""
    counts = {}
    with closing(sqlite3.connect(str(snapshot))) as con:
        tables = {t for t, _ in PATH_COLUMNS} | {"pipeline_runs"}
        present = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        trig = {n: sql for n, t, sql in con.execute(
            "SELECT name, tbl_name, sql FROM sqlite_master WHERE type='trigger'") if t in tables & present
                and "UPDATE" in (sql or "").upper().split(" ON ")[0]}
        try:
            con.execute("BEGIN")
            for name in trig:
                con.execute(f"DROP TRIGGER {name}")
            for table, col in PATH_COLUMNS:
                if table not in present:
                    continue
                rows = con.execute(f'SELECT rowid, "{col}" FROM "{table}" WHERE "{col}" IS NOT NULL').fetchall()
                changed = [(_basename(v), rid) for rid, v in rows if PRIVATE_PATH.search(str(v))]
                con.executemany(f'UPDATE "{table}" SET "{col}" = ? WHERE rowid = ?', changed)
                counts[f"{table}.{col}"] = len(changed)
            if "pipeline_runs" in present:
                rows = con.execute("SELECT rowid, manifest_json FROM pipeline_runs").fetchall()
                changed = [(_clean_manifest(m), rid) for rid, m in rows if m and _clean_manifest(m) != m]
                con.executemany("UPDATE pipeline_runs SET manifest_json = ? WHERE rowid = ?", changed)
                counts["pipeline_runs.manifest_json"] = len(changed)
            for sql in trig.values():
                con.execute(sql)
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    return counts


def scan_database(con) -> list[str]:
    """Whole-database check of a copy about to be shared: private paths and filled account values in every text
    column (JSON parsed where it is JSON), plus account-bearing NFL model-data pins. Empty means shareable."""
    problems = []
    tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    for t in tables:
        cols = [c[1] for c in con.execute(f'PRAGMA table_info("{t}")') if (c[2] or "TEXT").upper() in ("TEXT", "")]
        for col in cols:
            paths = values = 0
            for (v,) in con.execute(f'SELECT "{col}" FROM "{t}" WHERE "{col}" IS NOT NULL'):
                if not isinstance(v, str):
                    continue
                if PRIVATE_PATH.search(v):
                    paths += 1
                if v[:1] in "{[" and any(k in v for k in ACCOUNT_VALUE_KEYS + ('"accounts"',)):
                    try:
                        o = json.loads(v)
                    except ValueError:
                        continue
                    if _filled_account(o):
                        values += 1
            if paths:
                problems.append(f"{t}.{col}: {paths} values with a private path")
            if values:
                problems.append(f"{t}.{col}: {values} JSON values with account data")
    inv = inventory_account_pins(con)
    if inv["affected_runs"]:
        problems.append(f"{inv['affected_pins']} account-bearing model-data pins")
    return problems


def _filled_account(o) -> bool:
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "accounts" and v:
                return True
            if k in ACCOUNT_VALUE_KEYS and v not in (None, "", "None"):
                return True
            if _filled_account(v):
                return True
    elif isinstance(o, list):
        return any(_filled_account(v) for v in o)
    return False


def push(exchange: Path, db: Path) -> dict:
    """Shareable snapshot of gambling.sqlite + catalog into outbox/<UTC>/ (never overwritten).

    The copy is built and redacted in a private local folder first; only a copy that passes the whole-database scan,
    integrity and source re-read is published to the (synced) outbox, manifest last. The source database is never
    changed. Owner decision 2026-12-14 option (a) for account-bearing pins; PR #79 verification for the rest."""
    import shutil
    import tempfile

    from gambling.modeldata.store import Store

    db = Path(db)
    if not db.is_file():
        raise ExchangeError(f"{db} does not exist")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out = layout(exchange)["outbox"] / stamp
    if out.exists():
        raise ExchangeError(f"{out} exists; outbox snapshots are never overwritten")
    with tempfile.TemporaryDirectory(prefix="outbox_private_") as tmp:
        work = Path(tmp) / "gambling.sqlite"
        with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as con:
            _refuse_accounts(con)
            migrations = Store(con).snapshot(work)["migrations"]
        redacted = redact_account_pins(work)
        operational = redact_operational(work)
        with closing(sqlite3.connect(str(work))) as snap_con:
            snap_con.execute("VACUUM")
            integrity = snap_con.execute("PRAGMA integrity_check").fetchone()[0]
            problems = scan_database(snap_con)
            if integrity != "ok":
                raise ExchangeError(f"snapshot not shared: integrity {integrity}")
            if any("account" in p for p in problems):
                raise ExchangeError(f"snapshot not shared: account data remains after redaction: {problems}")
            # personal app (owner, 2026-12-15): leftover account data or paths are reported, not blocking
            warnings = problems
            catalog_rows = write_catalog(Store(snap_con), Path(tmp) / "catalog.csv")
            versions = snap_con.execute("SELECT COUNT(*) FROM md_dataset_versions").fetchone()[0]
            runs = snap_con.execute("SELECT COUNT(*) FROM md_model_runs").fetchone()[0]
        sha = _sha_file(work)
        out.mkdir(parents=True)
        shutil.copyfile(work, out / "gambling.sqlite")
        shutil.copyfile(Path(tmp) / "catalog.csv", out / "catalog.csv")
    if _sha_file(out / "gambling.sqlite") != sha:
        raise ExchangeError("published snapshot differs from the validated copy")
    Path(str(out / "gambling.sqlite") + ".sha256").write_text(f"{sha}  gambling.sqlite\n", encoding="utf-8")
    manifest = {"tool": TOOL, "created_utc": _utc(), "source_database": db.name,
                "snapshot": {"file": "gambling.sqlite", "sha256": sha, "bytes": (out / "gambling.sqlite").stat().st_size,
                             "migrations": migrations, "integrity_check": integrity},
                "catalog": {"file": "catalog.csv", "sha256": _sha_file(out / "catalog.csv"), "rows": catalog_rows},
                "dataset_versions": versions, "model_runs": runs, "contains_account_data": False,
                "whole_database_scan": "PASS" if not warnings else "WARNINGS",
                "scan_warnings": warnings,
                "redacted_account_pins": redacted, "redacted_operational": operational,
                "redaction_note": "this copy only; the source database is unchanged (owner decision 2026-12-14, "
                                  "option a; PR #79 verification)"}
    (out / "OUTBOX_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return {"path": str(out), **manifest}


def verify_outbox(snapshot_dir: Path) -> dict:
    """Recheck an outbox snapshot: file hashes, SQLite integrity, catalog vs database."""
    from gambling.modeldata.store import Store

    d = Path(snapshot_dir)
    m = json.loads((d / "OUTBOX_MANIFEST.json").read_text(encoding="utf-8"))
    problems = []
    if _sha_file(d / "gambling.sqlite") != m["snapshot"]["sha256"]:
        problems.append("snapshot SHA-256 differs from its manifest")
    if _sha_file(d / "catalog.csv") != m["catalog"]["sha256"]:
        problems.append("catalog SHA-256 differs from its manifest")
    with closing(sqlite3.connect((d / "gambling.sqlite").resolve().as_uri() + "?mode=ro", uri=True)) as con:
        if con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            problems.append("snapshot integrity_check failed")
        stored = {r[0] for r in con.execute("SELECT sha256 FROM md_source_files")}
        store = Store(con)
        bad = []
        for digest in sorted(stored):
            try:
                store.read_source(digest)
            except Exception as exc:  # noqa: BLE001 - any failure is a verification failure
                bad.append(f"{digest[:12]}: {exc}")
        if bad:
            problems.append(f"{len(bad)} sources do not re-read: {bad[:3]}")
        warnings = scan_database(con)          # reported, not a failure (personal app, 2026-12-15)
    with (d / "catalog.csv").open(encoding="utf-8", newline="") as fh:
        listed = {r["sha256"] for r in csv.DictReader(fh)}
    if listed != stored:
        problems.append("catalog and snapshot list different sources")
    return {"path": str(d), "ok": not problems, "problems": problems, "sources": len(stored),
            "privacy_warnings": warnings}


def latest_outbox(exchange: Path) -> Optional[Path]:
    out = layout(exchange)["outbox"]
    snaps = sorted(p for p in out.iterdir() if (p / "OUTBOX_MANIFEST.json").is_file()) if out.is_dir() else []
    return snaps[-1] if snaps else None


def status(exchange: Path) -> dict:
    """Inbox packages with their receipt state, plus the newest outbox snapshot and its age."""
    dirs = layout(exchange)
    packages = []
    if dirs["inbox"].is_dir():
        for p in sorted(x for x in dirs["inbox"].iterdir() if x.is_dir()):
            receipts = _receipts_for(exchange, p.name)
            last = receipts[-1] if receipts else None
            packages.append({"package_id": p.name, "status": last["status"] if last else "PENDING",
                             "receipts": len(receipts), "last_checked_utc": last["checked_utc"] if last else None})
    snap = latest_outbox(exchange)
    outbox = None
    if snap:
        m = json.loads((snap / "OUTBOX_MANIFEST.json").read_text(encoding="utf-8"))
        age = datetime.now(timezone.utc) - datetime.fromisoformat(m["created_utc"])
        outbox = {"path": str(snap), "created_utc": m["created_utc"], "age_hours": round(age.total_seconds() / 3600, 1),
                  "snapshot_sha256": m["snapshot"]["sha256"], "dataset_versions": m["dataset_versions"]}
    counts: dict = {}
    for p in packages:
        counts[p["status"]] = counts.get(p["status"], 0) + 1
    return {"exchange": str(exchange), "packages": packages, "counts": counts, "latest_outbox": outbox}
