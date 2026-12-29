"""Stable ``_current`` copies of each sport's newest bet sheet (owner setting 2026-12-22, all sports).

Every new sheet is still written once, immutably, in its own timestamped run folder. After it is written, the
sheet files are also copied to the sport's base folder under fixed names, so an external tool (Tableau) can point
at one path that always holds the newest sheet:

    data/daily/<SPORT>/<SPORT>_betsheet_pos_ev_current.csv / .xlsx   positive-EV view
    data/daily/<SPORT>/<SPORT>_betsheet_all_current.csv / .xlsx      every scored contract
    data/daily/NCAAFB/NCAAFB_betsheet_current.xlsx                    NCAAFB combined workbook
    data/daily/<SPORT>/<SPORT>_current.json                           which run the copies came from, with hashes

Each copy is written to a temporary file and then swapped in, so a reader never sees a half-written file. If the
target is open in another program (Windows refuses to replace it), that file keeps its previous version and the
JSON says ``LOCKED``; the run itself never fails because of a copy. A copy is a convenience view: the sealed run
folder stays the record, and these files are not pinned or archived.

Drive mirror (2026-12-28): the copies and the pointer are also written straight to
``G:\\My Drive\\Analytics\\Gambling\\run_archive\\daily\\<SPORT>`` (``GAMBLING_DRIVE_DAILY`` overrides) when that
folder exists, checked by SHA-256 after each swap. Before, the only Drive copy was the 7:00 AM NBA robocopy, which
ran before the 7:30 NFL and NCAAFB sheets and was skipped on a full disk, so the Drive "current" workbook could be
a day or more old. ``drive_mirror`` in the JSON says what happened. ``WRITTEN_LOCAL_DRIVE_FOLDER`` means the
local Google Drive folder holds the files; upload to the cloud is not observable here.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# Source file in the run folder -> name after "<SPORT>_" in the sport folder. First match per target wins.
_STANDARD = (("master_betsheet_pos_ev.csv", "betsheet_pos_ev_current.csv"),
             ("master_betsheet_pos_ev.xlsx", "betsheet_pos_ev_current.xlsx"),
             ("betsheet_v1.csv", "betsheet_all_current.csv"),
             ("betsheet_v1.xlsx", "betsheet_all_current.xlsx"),
             ("betsheet.csv", "betsheet_all_current.csv"),
             ("betsheet.xlsx", "betsheet_all_current.xlsx"))
FILES = {
    "NBA": _STANDARD, "NFL": _STANDARD, "NHL": _STANDARD, "NCAABB": _STANDARD,
    "NCAAFB": (("standardized_betsheet.xlsx", "betsheet_current.xlsx"),
               ("positive_ev.csv", "betsheet_pos_ev_current.csv"),
               ("master_betsheet_pos_ev.csv", "master_betsheet_pos_ev_current.csv"),
               ("three_model_moneylines.csv", "three_model_moneylines_current.csv"),
               ("all.csv", "betsheet_all_current.csv")),
}
RETRIES = 5


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _swap(src: Path, dest: Path, wait: float) -> str:
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    shutil.copyfile(src, tmp)
    for attempt in range(RETRIES):
        try:
            os.replace(tmp, dest)
            return "UPDATED"
        except PermissionError:  # open in another program (Windows); try again shortly, then keep the old copy
            if attempt + 1 < RETRIES:
                time.sleep(wait)
    try:
        tmp.unlink()
    except OSError:
        pass
    return "LOCKED"


def publish(daily_root: Path, sport: str, run_dir: Path, *, wait: float = 1.0,
            now_utc: Optional[str] = None) -> dict:
    """Copy ``run_dir``'s sheet files to ``daily_root/<sport>`` under ``<SPORT>_..._current`` names."""
    sport = sport.upper()
    run_dir = Path(run_dir)
    sport_dir = Path(daily_root) / sport
    sport_dir.mkdir(parents=True, exist_ok=True)
    manifest = sport_dir / f"{sport}_current.json"
    try:
        previous = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        previous = {}
    files, done = {}, set()
    for source, target in FILES.get(sport, _STANDARD):
        src = run_dir / source
        if target in done or not src.is_file():
            continue
        done.add(target)
        dest = sport_dir / f"{sport}_{target}"
        status = _swap(src, dest, wait)
        entry = {"source": str(src), "sha256": _sha(src), "bytes": src.stat().st_size, "status": status}
        if status != "UPDATED":   # the previous version stays: say which publication it belongs to and its age
            old = (previous.get("files") or {}).get(dest.name) or {}
            entry.update(retained_sha256=_sha(dest) if dest.is_file() else None,
                         retained_from_run=previous.get("run_dir") if old.get("status") == "UPDATED" else
                         old.get("retained_from_run"),
                         retained_published_utc=previous.get("published_utc") if old.get("status") == "UPDATED"
                         else old.get("retained_published_utc"),
                         retained_mtime_utc=datetime.fromtimestamp(dest.stat().st_mtime, timezone.utc)
                         .replace(microsecond=0).isoformat() if dest.is_file() else None)
        files[dest.name] = entry
    report = {"format": "betsheet-current/1", "sport": sport, "run_dir": str(run_dir),
              "published_utc": now_utc or datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
              "files": files,
              "note": "Convenience copies of the newest sheet; the sealed run folder is the record."}
    if files:
        report["drive_mirror"] = mirror = mirror_drive(sport_dir, sport, files, wait)
        if mirror.get("folder"):
            # the Drive pointer is written with the same content as the local one; a failure is recorded in both
            mirror["pointer"] = "UPDATED"
            st = _write(Path(mirror["folder"]) / manifest.name, json.dumps(report, indent=2) + "\n", wait)
            if st != "UPDATED":
                mirror.update(pointer=st, status="POINTER_NOT_WRITTEN")
        st = _write(manifest, json.dumps(report, indent=2) + "\n", wait)
        if st != "UPDATED":
            raise OSError(f"{manifest.name} not written: {st}")
    return report


def _write(dest: Path, text: str, wait: float) -> str:
    """Atomic text replace with the same retries as ``_swap``; ``LOCKED`` or ``FAILED: ...`` instead of raising for
    Drive targets, raising for the local pointer as before."""
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    try:
        tmp.write_text(text, encoding="utf-8")
    except OSError as exc:
        return f"FAILED: {type(exc).__name__}"
    for attempt in range(RETRIES):
        try:
            os.replace(tmp, dest)
            return "UPDATED"
        except PermissionError:
            if attempt + 1 < RETRIES:
                time.sleep(wait)
    try:
        tmp.unlink()
    except OSError:
        pass
    return "LOCKED"


DRIVE_DAILY = Path(r"G:\My Drive\Analytics\Gambling\run_archive\daily")


def mirror_drive(sport_dir: Path, sport: str, files: dict, wait: float = 1.0) -> dict:
    """Copy the fresh ``_current`` files to the Drive run-archive folder. Never raises."""
    from gambling.ops import operational
    if os.environ.get("GAMBLING_DRIVE_DAILY"):
        root = Path(os.environ["GAMBLING_DRIVE_DAILY"])
    elif operational(sport_dir):    # only the operational data folder on the scheduler machine publishes to Drive
        root = DRIVE_DAILY
    else:
        return {"status": "NO_DRIVE_FOLDER"}
    if not root.exists():
        return {"status": "NO_DRIVE_FOLDER"}
    try:
        from gambling.ops import disk
        if disk.check(sport_dir).get("status") == "BLOCKED":
            return {"status": "SKIPPED_DISK_BLOCKED"}
        target = root / sport
        target.mkdir(parents=True, exist_ok=True)
        states = {}
        for name, info in files.items():
            if info["status"] != "UPDATED":
                states[name] = "NOT_COPIED_LOCAL_" + info["status"]
                continue
            dest = target / name
            st = _swap(sport_dir / name, dest, wait)
            states[name] = st if st != "UPDATED" or _sha(dest) == info["sha256"] else "HASH_MISMATCH"
        ok = all(v == "UPDATED" for v in states.values())
        return {"status": "WRITTEN_LOCAL_DRIVE_FOLDER" if ok else "PARTIAL", "folder": str(target), "files": states,
                "cloud_sync": "NOT_VERIFIED"}
    except Exception as exc:  # noqa: BLE001 - a Drive copy must never fail a run
        return {"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"[:300]}


def publish_quietly(daily_root: Path, sport: str, run_dir: Path) -> Optional[dict]:
    """``publish`` for the pipelines: prints one line, never raises (a copy must not fail a run)."""
    try:
        r = publish(daily_root, sport, run_dir)
    except Exception as exc:
        print(f"  {sport} _current copy not written: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        return None
    if not r["files"]:
        print(f"  {sport} _current copy: no sheet files in {run_dir}", file=sys.stderr, flush=True)
        return r
    states = {v["status"] for v in r["files"].values()}
    where = Path(daily_root) / sport.upper()
    print(f"  {sport} _current copies ({len(r['files'])}) in {where}: {', '.join(sorted(states))}",
          file=sys.stderr, flush=True)
    return r
