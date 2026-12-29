"""Operational checks for the scheduler machine (no scoring, no model or account logic)."""
from __future__ import annotations

import os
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


def run_identity(path_text) -> str:
    """The run a publication belongs to: the run folder's name, written on Windows or POSIX. NCAAFB publishes from
    ``<run>/daily_betsheet``, so that folder resolves to its parent run (also for older records that stored
    ``daily_betsheet``, when the full path is known)."""
    t = str(path_text or "")
    if not t:
        return ""
    p = PureWindowsPath(t) if "\\" in t else Path(t)
    if p.name == "daily_betsheet":
        p = p.parent
    return p.name
