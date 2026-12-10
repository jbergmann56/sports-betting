"""Data gate: prove a sport's model-data store is complete, lossless and point-in-time correct.

The gate never writes the database it is given. It opens it read-only, takes a consistent
copy with the SQLite online backup API, runs every check on the copy, and confirms the
original file's SHA-256 is unchanged afterwards. It imports nothing, publishes nothing and
changes no release, role, tier or authorization.

Checks (gate step 5 of the data migration plan, plus the step-6 report fields):

* ``source_integrity`` - every source file behind the datasets (and every run pin) re-reads
  byte-for-byte with a matching SHA-256 and chunk count.
* ``lossless`` - every dataset version re-parses from its preserved source to the same rows,
  columns and content hash.
* ``idempotent_reimport`` - re-importing each version, and re-appending each growing master
  as a full re-export, adds no versions, rows or sources.
* ``point_in_time`` - ``version_as_of`` and ``master_rows(as_of=...)`` return exactly what was
  available at each version's time, and nothing before the first one.
* ``run_pins`` - every run that pins these datasets (or runs for the sport) materializes its
  inputs from the database alone. A sport with no runs is reported ``NOT_STARTED``, not PASS.
* ``authority_unchanged`` - registry and authorization tables are identical before and after.

    python -m gambling.modeldata gate --sport NBA [--dataset ID ...] [--out DIR]
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import tempfile
from datetime import timedelta
from pathlib import Path
from typing import Optional, Sequence

from gambling.modeldata.store import ModelDataError, Store, _ts, utcnow

GATE_TOOL = "gambling.modeldata.gate/1"
COUNTED = ("md_source_files", "md_dataset_versions", "md_dataset_rows", "md_dataset_version_events",
           "md_model_runs", "md_run_inputs")
AUTHORITY_TABLES = ("model_releases", "model_release_status", "model_release_files")
PASS, FAIL, NOT_STARTED = "PASS", "FAIL", "NOT_STARTED"


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _copy_readonly(src: Path, dest: Path) -> None:
    source = sqlite3.connect(Path(src).resolve().as_uri() + "?mode=ro", uri=True)
    target = sqlite3.connect(str(dest))
    try:
        source.backup(target)
    finally:
        target.close()
        source.close()


def _counts(store: Store) -> dict:
    return {t: int(store.fetchone(f"SELECT COUNT(*) FROM {t}")[0]) for t in COUNTED}


def _authority_digest(store: Store) -> dict:
    out = {}
    names = {r[0] for r in store.fetchall("SELECT name FROM sqlite_master WHERE type = 'table'")}
    for table in AUTHORITY_TABLES:
        if table not in names:
            continue
        rows = store.fetchall(f"SELECT * FROM {table} ORDER BY 1")
        out[table] = {"rows": len(rows), "sha256": hashlib.sha256(
            json.dumps(rows, default=str, separators=(",", ":")).encode("utf-8")).hexdigest()}
    return out


def _datasets(store: Store, sport: Optional[str], dataset_ids: Optional[Sequence[str]]) -> list[str]:
    if dataset_ids:
        known = {r[0] for r in store.fetchall("SELECT dataset_id FROM md_datasets")}
        missing = [d for d in dataset_ids if d not in known]
        if missing:
            raise ModelDataError(f"datasets not in the store: {missing}")
        return list(dataset_ids)
    if sport:
        return [r[0] for r in store.fetchall("SELECT dataset_id FROM md_datasets WHERE sport = ? "
                                             "ORDER BY dataset_id", (sport,))]
    return [r[0] for r in store.fetchall("SELECT dataset_id FROM md_datasets ORDER BY dataset_id")]


def _check(name: str, ok: bool, detail: dict) -> dict:
    return {"check": name, "status": PASS if ok else FAIL, **detail}


def _guarded(name: str, fn, *args) -> dict:
    """A damaged store must fail its check, not crash the gate."""
    try:
        return fn(*args)
    except (ModelDataError, KeyError, ValueError) as exc:
        return {"check": name, "status": FAIL, "error": f"{type(exc).__name__}: {exc}"}


def _version_rows(store: Store, dataset_id: str) -> list[dict]:
    keys = ("version_id", "version_label", "version_kind", "parent_version_id", "row_count", "source_sha256",
            "available_from_utc", "created_utc", "parser", "time_column", "game_key_column", "key_columns")
    out = []
    for r in store.fetchall(f"SELECT {', '.join(keys)} FROM md_dataset_versions WHERE dataset_id = ? "
                            "ORDER BY version_id", (dataset_id,)):
        v = dict(zip(keys, r))
        v["status"] = store.status(v["version_id"])
        out.append(v)
    return out


def _source_integrity(store: Store, digests: set[str]) -> dict:
    bad = []
    for d in sorted(digests):
        try:
            store.read_source(d)
        except ModelDataError as exc:
            bad.append({"sha256": d, "error": str(exc)})
    return _check("source_integrity", not bad, {"sources": len(digests), "failed": bad})


def _lossless(store: Store, versions: list[dict]) -> dict:
    bad, rows = [], 0
    for v in versions:
        try:
            r = store.verify_version(v["version_id"])
        except ModelDataError as exc:
            bad.append({"version_id": v["version_id"], "error": str(exc)})
            continue
        rows += r["rows"]
        if not r["lossless"]:
            bad.append({"version_id": v["version_id"], "error": "re-parsed rows differ from stored rows"})
    return _check("lossless", not bad, {"versions": len(versions), "rows": rows, "failed_versions": bad})


def _idempotent(store: Store, dataset_id: str, versions: list[dict], workdir: Path) -> dict:
    before = _counts(store)
    mismatched = []
    for v in versions:
        got = store.import_version(dataset_id, v["version_label"], v["source_sha256"], v["parser"], GATE_TOOL,
                                   available_from_utc=v["available_from_utc"], time_column=v["time_column"],
                                   game_key_column=v["game_key_column"],
                                   key_columns=json.loads(v["key_columns"]) if v["key_columns"] else None,
                                   parent_version_id=v["parent_version_id"], version_kind=v["version_kind"])
        if got != v["version_id"]:
            mismatched.append({"version_label": v["version_label"], "expected": v["version_id"], "got": got})
    appended = None
    chain = store.chain(dataset_id)
    if chain and store._version_meta(chain[0])["key_columns"]:
        master = store.materialize_master(dataset_id, workdir / f"{dataset_id.replace('/', '_')}_master.csv")
        appended = store.append_file(dataset_id, master.read_bytes(), master.name, GATE_TOOL,
                                     "data gate: full re-export of the current master")
    after = _counts(store)
    added = {t: after[t] - before[t] for t in COUNTED if after[t] != before[t]}
    ok = not mismatched and appended is None and not added
    return _check("idempotent_reimport", ok, {"versions_reimported": len(versions), "mismatched": mismatched,
                                              "master_reexport_appended_version": appended, "rows_added": added})


def _expected_master(store: Store, chain: list[int]) -> int:
    keys = store._version_meta(chain[0])["key_columns"]
    merged: dict = {}
    for n, vid in enumerate(chain):
        for i, row in enumerate(store.rows(vid)):
            k = tuple(row[c] for c in keys) if keys else (n, i)
            merged.pop(k, None)
            merged[k] = row
    return len(merged)


def _point_in_time(store: Store, dataset_id: str, versions: list[dict]) -> dict:
    chain = store.chain(dataset_id)
    problems, steps = [], []
    published = [v for v in versions if v["status"] == "PUBLISHED" and v["available_from_utc"]]
    if published:
        first = min(_ts(v["available_from_utc"]) for v in published)
        before_first = (first - timedelta(seconds=1)).isoformat()
        if store.version_as_of(dataset_id, before_first) is not None:
            problems.append({"cutoff": before_first, "issue": "a version is visible before the first one existed"})
    for v in published:
        cut = v["available_from_utc"]
        got = store.version_as_of(dataset_id, cut)
        same_time = {w["version_id"] for w in published if _ts(w["available_from_utc"]) == _ts(cut)}
        if got not in same_time:
            problems.append({"cutoff": cut, "issue": "version_as_of", "expected_one_of": sorted(same_time),
                             "got": got})
    by_id = {x["version_id"]: x for x in versions}
    for vid in chain:
        v = by_id[vid]
        parent = by_id.get(v["parent_version_id"]) if v["parent_version_id"] else None
        if parent and v["available_from_utc"] and parent["available_from_utc"] and \
                _ts(v["available_from_utc"]) < _ts(parent["available_from_utc"]):
            problems.append({"version_id": vid, "issue": "available before its parent version",
                             "available_from_utc": v["available_from_utc"],
                             "parent_available_from_utc": parent["available_from_utc"]})

    def seen_at(x: dict):
        return max([_ts(x["created_utc"])] + ([_ts(x["available_from_utc"])] if x["available_from_utc"] else []))

    prev = 0
    for vid in chain:
        cut = seen_at(by_id[vid]).isoformat()
        # independent of master_rows: the chain versions both created and available by the cutoff
        visible = [w for w in chain if seen_at(by_id[w]) <= _ts(cut)]
        expected = _expected_master(store, visible)
        got = len(store.master_rows(dataset_id, as_of_utc=cut))
        steps.append({"version_id": vid, "as_of_utc": cut, "master_rows": got, "expected": expected})
        if got != expected or got < prev:
            problems.append({"version_id": vid, "as_of_utc": cut, "master_rows": got, "expected": expected,
                             "previous": prev})
        prev = got
    return _check("point_in_time", not problems, {"published_versions": len(published), "chain": steps,
                                                  "problems": problems})


def _run_pins(store: Store, sport: Optional[str], version_ids: set[int], workdir: Path) -> dict:
    runs = {r[0] for r in store.fetchall("SELECT run_id FROM md_model_runs WHERE sport = ?", (sport,))} if sport \
        else set()
    if version_ids:
        marks = ",".join("?" * len(version_ids))
        runs |= {r[0] for r in store.fetchall(f"SELECT DISTINCT run_id FROM md_run_inputs WHERE version_id IN "
                                              f"({marks})", tuple(version_ids))}
    if not runs:
        return {"check": "run_pins", "status": NOT_STARTED, "runs": 0,
                "note": "no scoring run pins these inputs yet (gate step 4)"}
    bad = []
    pinned = 0
    for run_id in sorted(runs):
        try:
            paths = store.materialize_run(run_id, workdir / "runs" / run_id)
            pinned += len(paths)
        except ModelDataError as exc:
            bad.append({"run_id": run_id, "error": str(exc)})
    return _check("run_pins", not bad, {"runs": len(runs), "pinned_files": pinned, "failed": bad})


def run_gate(db: Path, sport: Optional[str] = None, dataset_ids: Optional[Sequence[str]] = None) -> dict:
    """Run every gate check on a private copy of ``db``; the original is never written."""
    db = Path(db)
    if not db.exists():
        raise ModelDataError(f"{db} does not exist")
    original_before = file_sha256(db)
    from gambling.db.migrate import connect
    with tempfile.TemporaryDirectory(prefix="modeldata_gate_") as tmp:
        work = Path(tmp)
        copy = work / "gate_copy.sqlite"
        _copy_readonly(db, copy)
        store = Store(connect(copy))
        try:
            integrity = store.fetchone("PRAGMA integrity_check")[0]
            counts_before, authority_before = _counts(store), _authority_digest(store)
            datasets = _datasets(store, sport, dataset_ids)
            report_sets, checks, all_versions, digests = [], [], set(), set()
            for dataset_id in datasets:
                versions = _version_rows(store, dataset_id)
                all_versions |= {v["version_id"] for v in versions}
                digests |= {v["source_sha256"] for v in versions}
                try:
                    master_records = len(store.master_rows(dataset_id))
                except ModelDataError:
                    master_records = None
                # read-only checks first; the re-import check writes to the private copy, so it runs last
                ds_checks = [_guarded("lossless", _lossless, store, versions),
                             _guarded("point_in_time", _point_in_time, store, dataset_id, versions),
                             _guarded("idempotent_reimport", _idempotent, store, dataset_id, versions, work)]
                statuses: dict = {}
                for v in versions:
                    statuses[v["status"] or "NONE"] = statuses.get(v["status"] or "NONE", 0) + 1
                report_sets.append({"dataset_id": dataset_id, "versions": len(versions),
                                    "rows": sum(v["row_count"] for v in versions),
                                    "master_records": master_records,
                                    "status_counts": statuses, "checks": ds_checks})
                checks += ds_checks
            if all_versions:
                marks = ",".join("?" * len(all_versions))
                digests |= {r[0] for r in store.fetchall(
                    f"SELECT source_sha256 FROM md_run_inputs WHERE version_id IN ({marks})", tuple(all_versions))}
            checks.append(_source_integrity(store, digests))
            pins = _run_pins(store, sport, all_versions, work)
            checks.append(pins)
            authority_after = _authority_digest(store)
            checks.append(_check("authority_unchanged", authority_before == authority_after,
                                 {"tables": authority_after}))
            counts_after = _counts(store)
        finally:
            store.con.close()
    original_after = file_sha256(db)
    failed = [c["check"] for c in checks if c["status"] == FAIL]
    if not datasets:
        status = NOT_STARTED
    elif failed or original_after != original_before or integrity != "ok":
        status = FAIL
    elif pins["status"] == NOT_STARTED:
        status = "PASS_WITHOUT_RUN_PINS"
    else:
        status = PASS
    return {
        "gate_tool": GATE_TOOL, "executed_utc": utcnow(), "status": status, "sport": sport,
        "database": {"path": str(db), "sha256_before": original_before, "sha256_after": original_after,
                     "unchanged": original_before == original_after, "integrity_check": integrity},
        "datasets": report_sets, "checks": [c for c in checks if c.get("check") in
                                            ("source_integrity", "run_pins", "authority_unchanged")],
        "failed_checks": failed,
        "row_counts_before": counts_before, "row_counts_on_copy_after": counts_after,
        "imported": 0, "published": 0, "authority_changes": "none",
    }


def to_markdown(report: dict) -> str:
    lines = [f"# Data gate: {report['sport'] or 'all datasets'} ({report['executed_utc'][:10]})", "",
             f"**Status: {report['status']}**. Database `{report['database']['path']}` "
             f"(SHA-256 `{report['database']['sha256_before'][:16]}...`) was copied and checked; the original "
             f"is {'unchanged' if report['database']['unchanged'] else 'CHANGED'}; integrity "
             f"`{report['database']['integrity_check']}`. Imported 0, published 0, authority changes: none.", "",
             "| Dataset | Versions | Rows | Master records | Lossless | Idempotent re-import | Point in time |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    for d in report["datasets"]:
        c = {x["check"]: x["status"] for x in d["checks"]}
        lines.append(f"| {d['dataset_id']} | {d['versions']} | {d['rows']} | {d['master_records']} | "
                     f"{c['lossless']} | {c['idempotent_reimport']} | {c['point_in_time']} |")
    lines += ["", "| Check | Status | Detail |", "| --- | --- | --- |"]
    for c in report["checks"]:
        detail = {k: v for k, v in c.items() if k not in ("check", "status", "tables")}
        lines.append(f"| {c['check']} | {c['status']} | {json.dumps(detail, default=str)[:160]} |")
    return "\n".join(lines) + "\n"
