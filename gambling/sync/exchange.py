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


def redact_account_pins(snapshot: Path) -> list[dict]:
    """Remove model-data pins whose bytes carry account fields from an OUTBOX SNAPSHOT copy (never the live database).

    Owner decision 2026-12-14 (option a): the live store keeps the 22 account-bearing NFL pins written by the F9 daily
    pin (append-only, unchanged); the copy shared with ChatGPT leaves them out. In the snapshot only, the append-only
    delete triggers are lifted for the three tables, the pins and their now-unreferenced bytes are deleted, the
    triggers are restored with their original SQL, and the file is VACUUMed so the bytes are physically gone. The
    snapshot is then rescanned; any account-bearing pin left, or a redacted object still referenced elsewhere, stops
    the push."""
    from gambling.modeldata.nfl_exchange import inventory_store
    from gambling.modeldata.store import Store
    snapshot = Path(snapshot)
    redacted = []
    with closing(sqlite3.connect(str(snapshot))) as con:
        inv = inventory_store(Store(con))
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
        left = inventory_store(Store(con))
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


def push(exchange: Path, db: Path) -> dict:
    """Consistent snapshot of gambling.sqlite + catalog into outbox/<UTC>/ (never overwritten)."""
    from gambling.modeldata.store import Store

    db = Path(db)
    if not db.is_file():
        raise ExchangeError(f"{db} does not exist")
    with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as con:
        _refuse_accounts(con)
        store = Store(con)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out = layout(exchange)["outbox"] / stamp
        if out.exists():
            raise ExchangeError(f"{out} exists; outbox snapshots are never overwritten")
        out.mkdir(parents=True)
        snap = store.snapshot(out / "gambling.sqlite")
        redacted = redact_account_pins(out / "gambling.sqlite")
        if redacted:            # the copy changed: hash it again
            snap["sha256"] = _sha_file(out / "gambling.sqlite")
            snap["bytes"] = (out / "gambling.sqlite").stat().st_size
            Path(str(out / "gambling.sqlite") + ".sha256").write_text(f"{snap['sha256']}  gambling.sqlite\n",
                                                                         encoding="utf-8")
        with closing(sqlite3.connect(str(out / "gambling.sqlite"))) as snap_con:
            integrity = snap_con.execute("PRAGMA integrity_check").fetchone()[0]
            catalog_rows = write_catalog(Store(snap_con), out / "catalog.csv")
            versions = snap_con.execute("SELECT COUNT(*) FROM md_dataset_versions").fetchone()[0]
            runs = snap_con.execute("SELECT COUNT(*) FROM md_model_runs").fetchone()[0]
    manifest = {"tool": TOOL, "created_utc": _utc(), "source_database": str(db),
                "snapshot": {"file": "gambling.sqlite", "sha256": snap["sha256"], "bytes": snap["bytes"],
                             "migrations": snap["migrations"], "integrity_check": integrity},
                "catalog": {"file": "catalog.csv", "sha256": _sha_file(out / "catalog.csv"), "rows": catalog_rows},
                "dataset_versions": versions, "model_runs": runs, "contains_account_data": False,
                "redacted_account_pins": redacted,
                "redaction_note": "account-bearing model-data pins are removed from this copy only; the source "
                                  "database is unchanged (owner decision 2026-12-14, option a)" if redacted else None}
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
        from gambling.modeldata.nfl_exchange import inventory_store
        if inventory_store(store)["affected_runs"]:
            problems.append("account-bearing model-data pins in the snapshot")
    with (d / "catalog.csv").open(encoding="utf-8", newline="") as fh:
        listed = {r["sha256"] for r in csv.DictReader(fh)}
    if listed != stored:
        problems.append("catalog and snapshot list different sources")
    return {"path": str(d), "ok": not problems, "problems": problems, "sources": len(stored)}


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
