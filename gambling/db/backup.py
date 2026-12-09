"""Nightly snapshot of the live SQLite databases (user decision 2026-12-09).

A live database is never copied as a file: SQLite's backup API takes a consistent snapshot even while the file is
open, the snapshot must pass ``PRAGMA integrity_check``, and only then is it compressed (xz) and written to the
destination with SHA-256 sums and a manifest. Old snapshots beyond ``keep`` are removed, only those this module
created (``db_backup_<UTC stamp>`` folders that contain its manifest).
"""
from __future__ import annotations

import hashlib
import json
import lzma
import shutil
import sqlite3
import tempfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

PREFIX = "db_backup_"
MANIFEST = "BACKUP_MANIFEST.json"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(sources: dict[str, Path], dest_root: Path, *, keep: int = 14, now: Optional[datetime] = None) -> dict:
    """Snapshot each ``name -> database`` into ``dest_root/db_backup_<stamp>/<name>.sqlite.xz``."""
    now = now or datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    dest_root = Path(dest_root)
    out_dir = dest_root / f"{PREFIX}{stamp}"
    out_dir.mkdir(parents=True, exist_ok=False)
    files = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, src in sources.items():
            src = Path(src)
            if not src.is_file():
                files[name] = {"status": "MISSING", "source": str(src)}
                continue
            copy = Path(tmp) / f"{name}.sqlite"
            with closing(sqlite3.connect(src.resolve().as_uri() + "?mode=ro", uri=True)) as s, \
                    closing(sqlite3.connect(copy)) as d:
                s.backup(d)
            with closing(sqlite3.connect(copy)) as c:
                check = c.execute("PRAGMA integrity_check").fetchone()[0]
            if check != "ok":
                files[name] = {"status": "INTEGRITY_FAILED", "source": str(src), "integrity_check": check}
                continue
            target = out_dir / f"{name}.sqlite.xz"
            with open(copy, "rb") as fi, lzma.open(target, "wb", preset=6) as fo:
                shutil.copyfileobj(fi, fo, 1 << 20)
            files[name] = {"status": "OK", "source": str(src), "snapshot_bytes": copy.stat().st_size,
                           "snapshot_sha256": _sha(copy), "file": target.name, "xz_bytes": target.stat().st_size,
                           "xz_sha256": _sha(target), "integrity_check": "ok"}
    manifest = {"created_utc": now.isoformat(), "method": "sqlite3 backup API -> integrity_check -> xz",
                "restore": "xz -d <name>.sqlite.xz (or Python lzma), check its sha256 against snapshot_sha256, "
                           "then copy over data/<name>.sqlite while nothing is running",
                "files": files}
    (out_dir / MANIFEST).write_bytes(json.dumps(manifest, indent=2).encode("utf-8"))
    removed = prune(dest_root, keep)
    ok = all(f["status"] == "OK" for f in files.values())
    return {"status": "OK" if ok else "INCOMPLETE", "dir": str(out_dir), "files": files, "pruned": removed}


def prune(dest_root: Path, keep: int) -> list[str]:
    """Remove this module's snapshot folders beyond the newest ``keep``; never touches anything else."""
    ours = sorted(p for p in Path(dest_root).glob(f"{PREFIX}*")
                  if p.is_dir() and (p / MANIFEST).is_file() and len(p.name) == len(PREFIX) + 16)
    gone = ours[:-keep] if keep > 0 else []
    for p in gone:
        shutil.rmtree(p)
    return [p.name for p in gone]


__all__ = ["MANIFEST", "PREFIX", "prune", "snapshot"]
