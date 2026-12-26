"""Move append-only model-data rows from a verified working copy into the live database, byte for byte.

Some work (an R4-style transfer, for example) has to run where the live ``gambling.sqlite`` cannot be written
safely, such as a shell whose SQLite locks are invisible to the Windows scheduler. Run it against a copy there,
verify it, then:

  export  rows present in AFTER and not in BEFORE, for the append-only ``md_*`` tables below (sources, runs, datasets); every BEFORE row
          must be unchanged in AFTER (the work only appended). Writes a small delta SQLite + its SHA-256.
  apply   on the live database (natively, so locks are shared with other writers): back it up with the SQLite
          backup API, then in one IMMEDIATE transaction insert each delta row that is absent and require an
          identical row where the key exists. Then re-hash every delta source file from the live chunks, check
          references and ``quick_check``. Re-applying the same delta inserts nothing.

Standard library only, so the live apply does not depend on a model environment.

  python scripts/modeldata_delta.py export --before BEFORE.sqlite --after AFTER.sqlite --out delta.sqlite
  python scripts/modeldata_delta.py apply --delta delta.sqlite --db data/gambling.sqlite --backup-dir data/backups
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

# Parents first. (table, key columns)
TABLES = [
    ("md_source_files", ("sha256",)),
    ("md_source_file_chunks", ("sha256", "chunk_no")),
    ("md_model_runs", ("run_id",)),
    ("md_run_releases", ("run_id", "release_id")),
    ("md_run_inputs", ("run_id", "stage_path")),
    ("md_datasets", ("dataset_id",)),
    ("md_dataset_versions", ("version_id",)),
    ("md_dataset_columns", ("version_id", "ordinal")),
    ("md_dataset_rows", ("version_id", "row_no")),
    ("md_dataset_version_events", ("event_id",)),
]
# Dataset version and event ids are AUTOINCREMENT integers: if the live database gained other versions after the
# working copy was taken, an id in the delta can already exist with different content, and apply refuses (no
# partial write). Re-run the work on a fresh copy then.


class DeltaError(Exception):
    pass


def _cols(con, table):
    return [r[1] for r in con.execute(f"PRAGMA table_info({table})")]


def _rows(con, table, cols, keys):
    order = ",".join(keys)
    return {tuple(r[cols.index(k)] for k in keys): tuple(r)
            for r in con.execute(f"SELECT {','.join(cols)} FROM {table} ORDER BY {order}")}


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def export(before: Path, after: Path, out: Path) -> dict:
    if out.exists():
        raise DeltaError(f"{out} exists")
    b = sqlite3.connect(f"file:{before}?mode=ro", uri=True)
    a = sqlite3.connect(f"file:{after}?mode=ro", uri=True)
    d = sqlite3.connect(out)
    counts = {}
    try:
        for table, keys in TABLES:
            cols = _cols(a, table)
            if cols != _cols(b, table):
                raise DeltaError(f"{table}: schemas differ")
            old, new = _rows(b, table, cols, keys), _rows(a, table, cols, keys)
            changed = [k for k, v in old.items() if new.get(k) != v]
            if changed:
                raise DeltaError(f"{table}: {len(changed)} existing rows changed or removed (e.g. {changed[0]})")
            add = [new[k] for k in sorted(set(new) - set(old))]
            sql = a.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()[0]
            d.execute(sql)
            d.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(cols))})", add)
            counts[table] = len(add)
        d.execute("CREATE TABLE delta_meta(key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        meta = {"format": "modeldata-delta/1", "before_sha256": file_sha(before), "after_sha256": file_sha(after),
                "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "rows": json.dumps(counts)}
        d.executemany("INSERT INTO delta_meta VALUES (?, ?)", meta.items())
        d.commit()
    finally:
        for c in (a, b, d):
            c.close()
    return {"delta": str(out), "delta_sha256": file_sha(out), "rows": counts,
            "before_sha256": meta["before_sha256"], "after_sha256": meta["after_sha256"]}


def apply(delta: Path, db: Path, backup_dir: Path | None) -> dict:
    if not db.is_file():
        raise DeltaError(f"{db} not found")
    for suffix in ("-journal", "-wal"):
        if Path(str(db) + suffix).exists():
            raise DeltaError(f"{db}{suffix} exists; resolve it before applying")
    src = sqlite3.connect(f"file:{delta}?mode=ro", uri=True)
    report = {"delta": str(delta), "delta_sha256": file_sha(delta), "db": str(db), "inserted": {}, "identical": {}}
    con = sqlite3.connect(db, timeout=60, isolation_level=None)
    try:
        if backup_dir:
            backup_dir.mkdir(parents=True, exist_ok=True)
            bpath = backup_dir / f"{db.stem}_pre_delta_{dt.datetime.now(dt.timezone.utc):%Y%m%dT%H%M%SZ}{db.suffix}"
            with sqlite3.connect(bpath) as bcon:
                con.backup(bcon)
            bcon.close()
            report["backup"], report["backup_sha256"] = str(bpath), file_sha(bpath)
        con.execute("BEGIN IMMEDIATE")
        try:
            for table, keys in TABLES:
                cols = _cols(src, table)
                if cols != _cols(con, table):
                    raise DeltaError(f"{table}: live schema differs from delta")
                ins = same = 0
                where = " AND ".join(f"{k} = ?" for k in keys)
                for row in src.execute(f"SELECT {','.join(cols)} FROM {table}"):
                    key = [row[cols.index(k)] for k in keys]
                    cur = con.execute(f"SELECT {','.join(cols)} FROM {table} WHERE {where}", key).fetchone()
                    if cur is None:
                        con.execute(f"INSERT INTO {table} VALUES ({','.join('?' * len(cols))})", row)
                        ins += 1
                    elif tuple(cur) == tuple(row):
                        same += 1
                    else:
                        raise DeltaError(f"{table} {key}: live row differs from delta")
                report["inserted"][table], report["identical"][table] = ins, same
            # Every delta source must re-hash from the live chunks; every reference must resolve.
            for sha, nbytes, n in src.execute("SELECT sha256, bytes, chunk_count FROM md_source_files"):
                chunks = con.execute("SELECT data FROM md_source_file_chunks WHERE sha256 = ? ORDER BY chunk_no",
                                     (sha,)).fetchall()
                data = b"".join(bytes(c[0]) for c in chunks)
                if len(chunks) != n or len(data) != nbytes or hashlib.sha256(data).hexdigest() != sha:
                    raise DeltaError(f"source {sha} failed verification after insert")
            missing = con.execute(
                "SELECT COUNT(*) FROM md_run_inputs i LEFT JOIN md_source_files s ON s.sha256 = i.source_sha256 "
                "WHERE s.sha256 IS NULL").fetchone()[0]
            missing += con.execute(
                "SELECT COUNT(*) FROM md_run_releases r LEFT JOIN model_releases m ON m.release_id = r.release_id "
                "WHERE m.release_id IS NULL").fetchone()[0]
            missing += con.execute(
                "SELECT COUNT(*) FROM md_dataset_versions v LEFT JOIN md_source_files s ON s.sha256 = v.source_sha256 "
                "WHERE s.sha256 IS NULL").fetchone()[0]
            missing += con.execute(
                "SELECT COUNT(*) FROM md_dataset_versions v LEFT JOIN md_datasets d ON d.dataset_id = v.dataset_id "
                "WHERE d.dataset_id IS NULL").fetchone()[0]
            if missing:
                raise DeltaError(f"{missing} unresolved references after insert")
            con.execute("COMMIT")
        except BaseException:
            con.execute("ROLLBACK")
            raise
        report["quick_check"] = con.execute("PRAGMA quick_check").fetchone()[0]
        report["sources_verified"] = src.execute("SELECT COUNT(*) FROM md_source_files").fetchone()[0]
    finally:
        con.close()
        src.close()
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export")
    e.add_argument("--before", type=Path, required=True)
    e.add_argument("--after", type=Path, required=True)
    e.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("apply")
    p.add_argument("--delta", type=Path, required=True)
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--backup-dir", type=Path)
    a = ap.parse_args(argv)
    try:
        r = export(a.before, a.after, a.out) if a.cmd == "export" else apply(a.delta, a.db, a.backup_dir)
    except DeltaError as exc:
        print(json.dumps({"status": "REFUSED", "error": str(exc)}))
        return 2
    print(json.dumps({"status": "OK", **r}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
