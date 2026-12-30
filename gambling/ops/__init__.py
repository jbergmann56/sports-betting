"""Operational checks for the scheduler machine (no scoring, no model or account logic)."""
from __future__ import annotations

import os
import re
from pathlib import Path, PureWindowsPath


def operational(path) -> bool:
    """True only for the operational data folder (or a path inside it) on the Windows scheduler machine.

    Real Drive destinations (backups, weekly exports, ``run_archive``, ``operational_status``) are used by default only
    for that folder. A test or replay working in a temporary folder never reads or writes them, even on the scheduler
    machine. An explicit environment override (``GAMBLING_DB_BACKUPS``, ``GAMBLING_PNL_WEEKLY``, ``GAMBLING_DRIVE_DAILY``,
    ``GAMBLING_OPERATIONAL_STATUS``) still applies, for deliberate integration tests.
    """
    if not _windows() or path is None:
        return False
    from gambling.config import default_paths
    try:
        home = default_paths().data_dir.resolve()
        p = Path(path).resolve()
    except OSError:
        return False
    return p == home or home in p.parents


def _windows() -> bool:
    return os.name == "nt"


RUN_STAMP = re.compile(r"^\d{8}T\d{6}Z")
SLATE_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SUBFOLDERS = ("daily_betsheet", "scored", "capture")


def run_identity(path_text) -> str:
    """The run a publication belongs to: the run folder's name, written on Windows or POSIX.

    Sheets are written below the run folder in some sports, and those sub-folders resolve to their run:
    NCAAFB ``<run>/daily_betsheet``; NHL ``<run>/capture/scored``; an NBA board's slate folder ``<run>/<YYYY-MM-DD>``.
    A path's last ``<stamp>`` folder (``YYYYMMDDTHHMMSSZ...``) wins when present."""
    t = str(path_text or "")
    if not t:
        return ""
    p = PureWindowsPath(t) if "\\" in t else Path(t)
    parts = [x for x in p.parts if x not in ("\\", "/")]
    for name in reversed(parts):
        if RUN_STAMP.match(name):
            return name
    while p.name in SUBFOLDERS or (SLATE_DAY.match(p.name) and RUN_STAMP.match(p.parent.name)):
        p = p.parent
    return p.name
