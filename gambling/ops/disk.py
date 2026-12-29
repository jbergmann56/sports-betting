"""Disk-capacity preflight for scheduled writes (added 2026-12-28).

Why: from 2026-12-22 the scheduler PC's C: drive ran out of space. Frozen-replay certification checks failed
("[WinError 112] There is not enough space on the disk"), the 12/28 NFL run wrote its sheet but not its input pin
("database or disk is full") and the Drive archive copy failed. A run that starts with too little space can stop
half-way between files that belong together.

Rule:
- Below ``BLOCK_GB`` free (default 0.5 GB) a scheduled write command refuses to start. It prints one
  ``[disk] BLOCKED`` line and exits ``EXIT_DISK_BLOCKED`` before writing anything, so there are no partial writes.
  The failed scheduled run is visible in the task log; it is not a clean certification day.
- Below ``WARN_GB`` free (default 20 GB, the operating headroom target) it prints a ``[disk] LOW`` warning and
  continues.
- ``GAMBLING_DISK_BLOCK_GB`` and ``GAMBLING_DISK_WARN_GB`` override the defaults (owner setting, not per run).

Nothing here deletes or moves files.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

WARN_GB = 20.0
BLOCK_GB = 0.5
EXIT_DISK_BLOCKED = 3
GB = 1024 ** 3


def _threshold(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except ValueError:
        return default


def check(path: Path) -> dict:
    """Free space of the volume holding ``path`` (its nearest existing parent)."""
    p = Path(path)
    while not p.exists() and p != p.parent:
        p = p.parent
    usage = shutil.disk_usage(p)
    warn, block = _threshold("GAMBLING_DISK_WARN_GB", WARN_GB), _threshold("GAMBLING_DISK_BLOCK_GB", BLOCK_GB)
    free_gb = usage.free / GB
    status = "BLOCKED" if free_gb < block else "LOW" if free_gb < warn else "OK"
    return dict(path=str(p), free_gb=round(free_gb, 2), total_gb=round(usage.total / GB, 2), warn_gb=warn,
                block_gb=block, status=status, checked_utc=datetime.now(timezone.utc).isoformat())


def preflight(path: Path, purpose: str, stream=None) -> int:
    """0 to go ahead (``OK`` or ``LOW``), ``EXIT_DISK_BLOCKED`` to stop before any write."""
    stream = stream or sys.stderr
    r = check(path)
    if r["status"] == "OK":
        return 0
    line = (f"[disk] {r['status']}: {r['free_gb']:.2f} GB free of {r['total_gb']:.0f} GB on {r['path']} "
            f"(warn below {r['warn_gb']:g} GB, block below {r['block_gb']:g} GB) before '{purpose}'")
    if r["status"] == "BLOCKED":
        line += "; nothing was written. Free space on the drive, then run again"
    print(line, file=stream, flush=True)
    try:  # best effort: a few hundred bytes; never the reason a run stops
        log = Path(path) / "logs" / "disk-preflight.jsonl"
        if log.parent.is_dir():
            with log.open("a", encoding="utf-8") as f:
                f.write(json.dumps(dict(r, purpose=purpose)) + "\n")
    except OSError:
        pass
    return EXIT_DISK_BLOCKED if r["status"] == "BLOCKED" else 0


def main(argv=None) -> int:
    """``python -m gambling.ops.disk DATA_DIR [PURPOSE]``: for batch files (exit 3 when blocked)."""
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("usage: python -m gambling.ops.disk DATA_DIR [PURPOSE]", file=sys.stderr)
        return 2
    rc = preflight(Path(argv[0]), argv[1] if len(argv) > 1 else "batch step", stream=sys.stdout)
    r = check(Path(argv[0]))
    print(f"[disk] {r['status']}: {r['free_gb']:.2f} GB free")
    return rc


if __name__ == "__main__":
    sys.exit(main())
