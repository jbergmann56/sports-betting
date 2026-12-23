"""Capture status beside each sport's bet sheets (owner setting 2026-12-22, all sports).

When a scheduled capture fails (for example every Bovada board URL stale even after the PR #84 cache-key
request), no new sheet is written: the 900-second freshness rule never scores old prices. Sealed run folders are
immutable, so the notice is written next to them instead:

* ``data/daily/<SPORT>/capture_status.html`` and ``capture_status.json``: the latest capture outcome, the last
  good sheet folder, and how to rerun by hand. Rewritten on every morning run (FAILED or OK).
* ``data/daily/<SPORT>/capture_incidents.jsonl``: one appended line per failure; never rewritten.

A manual rerun is ``scripts\\morning_<sport>.bat`` (or ``python -m gambling morning <SPORT>``), or ask Claude in
the project chat to run it on the PC. A manual run is not a scheduled run for certification.
"""
from __future__ import annotations

import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

RUN_ID = re.compile(r"^\d{8}T\d{6}Z$")
CAPTURE_ID = re.compile(r"^\d{8}T\d{6}Z_[0-9a-f]{6}$")


def _utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def newest_capture(captures: Path, sport: str, since_utc: Optional[str] = None) -> Optional[dict]:
    """Manifest of the newest capture folder that covers ``sport`` (started at or after ``since_utc``)."""
    captures = Path(captures)
    if not captures.is_dir():
        return None
    for folder in sorted((d for d in captures.iterdir() if d.is_dir() and CAPTURE_ID.match(d.name)), reverse=True):
        path = folder / "manifest.json"
        if not path.is_file():
            continue
        try:
            manifest = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if since_utc and str(manifest.get("started_utc", "")) < since_utc:
            return None
        if sport in (manifest.get("sports") or {}):
            manifest["run_dir"] = str(folder)
            return manifest
    return None


def last_good_run(daily_dir: Path) -> Optional[Path]:
    """Newest sealed or recorded run folder under ``daily/<SPORT>`` (any of week, date or runs/<date> layouts)."""
    daily_dir = Path(daily_dir)
    if not daily_dir.is_dir():
        return None
    best: Optional[Path] = None
    for manifest in daily_dir.glob("**/manifest.json"):
        run = manifest.parent
        if RUN_ID.match(run.name) and (best is None or run.name > best.name):
            best = run
    return best


def _sheet_page(run: Optional[Path]) -> Optional[Path]:
    if run is None:
        return None
    for name in ("master_betsheet_pos_ev.html", "board/betsheet_interactive.html", "betsheet_interactive.html",
                 "nba_inline.html", "betsheet_v1.xlsx", "betsheet.xlsx"):
        if (run / name).is_file():
            return run / name
    return None


def record(daily_root: Path, sport: str, *, ok: bool, step: str, exit_code: int,
           capture: Optional[dict] = None, mode: str = "scheduled", now_utc: Optional[str] = None) -> dict:
    """Write ``capture_status.{json,html}`` for ``sport`` and, on failure, append an incident line."""
    sport_dir = Path(daily_root) / sport
    sport_dir.mkdir(parents=True, exist_ok=True)
    good = last_good_run(sport_dir)
    page = _sheet_page(good)
    detail = None
    if capture:
        info = (capture.get("sports") or {}).get(sport) or {}
        detail = {"capture_run_id": capture.get("run_id"), "status": info.get("status"),
                  "detail": info.get("detail"), "capture_dir": capture.get("run_dir"),
                  "stale_fallback": (capture.get("config") or {}).get("stale_fallback"),
                  "cache_key": (capture.get("config") or {}).get("cache_key")}
    status = {
        "format": "capture-status/1", "sport": sport, "state": "OK" if ok else "FAILED",
        "checked_utc": now_utc or _utc(), "mode": mode, "step": step, "exit_code": exit_code,
        "capture": detail,
        "last_good_run": str(good) if good else None,
        "last_good_sheet": str(page) if page else None,
        "manual_rerun": f"scripts\\morning_{sport.lower()}.bat  (or ask Claude in the project chat to run it)",
        "note": "No sheet is made from prices older than 900 seconds. A manual run is not a scheduled run "
                "for certification.",
    }
    (sport_dir / "capture_status.json").write_text(json.dumps(status, indent=2) + "\n", encoding="utf-8")
    (sport_dir / "capture_status.html").write_text(render(status), encoding="utf-8")
    if not ok:
        with (sport_dir / "capture_incidents.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(status, sort_keys=True) + "\n")
    return status


def render(status: dict) -> str:
    e = lambda v: html.escape("" if v is None else str(v))
    failed = status["state"] != "OK"
    cap = status.get("capture") or {}
    colour = "#b42318" if failed else "#067647"
    title = (f"{status['sport']}: capture FAILED, no new sheet" if failed
             else f"{status['sport']}: latest capture OK")
    rows = [("Checked (UTC)", status["checked_utc"]), ("Run", f"{status['mode']} · step {status['step']} · "
            f"exit {status['exit_code']}"), ("Capture", cap.get("capture_run_id")), ("Feed status", cap.get("status")),
            ("Detail", cap.get("detail")), ("Stale fallback", cap.get("stale_fallback")),
            ("Last good run", status.get("last_good_run")), ("Last good sheet", status.get("last_good_sheet"))]
    body = "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in rows)
    action = (f"<p><b>Rerun by hand:</b> <code>{e(status['manual_rerun'])}</code></p>" if failed else "")
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{e(title)}</title>"
            "<style>body{font:14px system-ui,sans-serif;margin:24px;max-width:860px}"
            f".b{{background:{colour};color:#fff;padding:12px 16px;border-radius:6px;font-weight:600}}"
            "th{text-align:left;padding:4px 12px 4px 0;vertical-align:top}td{padding:4px 0;word-break:break-all}"
            "</style></head><body>"
            f"<div class='b'>{e(title)}</div><table>{body}</table>{action}"
            f"<p>{e(status['note'])}</p></body></html>\n")
