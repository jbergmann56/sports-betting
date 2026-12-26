"""One NBA bet sheet per run (user decision 2026-12-09).

A run scores every game on the board (every slate date in the capture from today on, or the dates asked for) and
writes ONE folder named for when it ran::

    data/daily/NBA/runs/<run date, Central>/<run id>/
        master_betsheet_pos_ev.html/.xlsx/.csv   the sheet: every positive-EV signal of every date
        betsheet_v1.csv/.json/.xlsx               every scored contract of every date
        betsheet_v1_positive_ev.csv
        manifest.json                             run-level record (dates, per-date manifests, hashes)
        slates/<game date>/                       the per-date record: inputs, features, forecasts, context, sheet
        run_archive.json                          seal over the whole run (written last)

Each date is scored by the validated per-date pipeline (``nba.run_nba_daily``) into ``slates/<date>``; this module
only combines and records. Rows keep their game date. Signal Status compares each date with the latest earlier
run that scored that date (a run folder, or a pre-2026-12-09 ``daily/NBA/<date>/<run id>`` folder).
"""
from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.pipeline import nba_partial, run_archive
from gambling.pipeline.common import CENTRAL, PipelineError, capture_slates, git_commit, priced_games
from gambling.pipeline.nba import run_nba_daily, runtime_environment
from gambling.pipeline.nba_v1 import off_board_removed, previous_positive_view, write_sheet_outputs

RUNS = Path("daily") / "NBA" / "runs"
PIPELINE_ID = "gambling.pipeline.nba_run/1"


def _read_rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def previous_for_slate(out_root: Path, slate: str, before_run_id: str) -> Optional[Path]:
    """Latest earlier per-date folder that scored ``slate`` (new run folders first, then the old layout)."""
    out_root = Path(out_root)
    cands = [p for p in out_root.glob(f"{RUNS.as_posix()}/*/*/slates/{slate}")
             if p.parent.parent.name < before_run_id and (p / "betsheet.csv").is_file()]
    old = out_root / "daily" / "NBA" / slate
    if old.is_dir():
        cands += [p for p in old.iterdir() if p.is_dir() and p.name < before_run_id and (p / "betsheet.csv").is_file()]
    if not cands:
        return None
    return max(cands, key=lambda p: p.parent.parent.name if p.parent.name == "slates" else p.name)


SCHEDULE_SETTING = Path(__file__).resolve().parents[2] / "scripts" / "betsheet_schedule.json"
POSTSEASON = "POSTSEASON_OUT_OF_SCOPE"


def regular_season_end(setting: Path = SCHEDULE_SETTING) -> Optional[str]:
    """The NBA regular season's last day (Central) from the bet-sheet timetable setting, or None if unreadable."""
    try:
        return json.loads(Path(setting).read_text(encoding="utf-8"))["sports"]["NBA"]["season"]["end"]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def run_nba_board(quotes_csv: Path, out_root: Path, scoring_db: Optional[Path], *,
                  dates: Optional[list[str]] = None, board: Optional[dict] = None,
                  now: Optional[datetime] = None, previous_lookup=previous_for_slate, **daily_kwargs) -> dict:
    """Score every date of the board into one run folder; return the run manifest (with ``run_dir``)."""
    started = now or datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    today = started.astimezone(CENTRAL).date().isoformat()
    if dates is None:
        if board is not None:
            raise PipelineError("a pasted board needs its game date (--date)")
        dates = capture_slates(Path(quotes_csv), "NBA", today)
        if not dates:
            raise PipelineError(f"the capture has no NBA games from {today} (Central) onward")
    run_dir = Path(out_root) / RUNS / today / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    slates, rows, removed, problems, current_to = {}, [], [], {}, set()
    season_end = regular_season_end()
    for slate in sorted(dates):
        if season_end and slate > season_end:
            # Owner decision 2026-12-25 ("same approach as NFL"): the frozen R4/R3 releases are regular-season models;
            # play-in and playoff dates are outside their scope, so they are not scored, by schedule or by hand.
            problems[slate] = (f"{POSTSEASON}: after the regular season (ends {season_end}, "
                               f"scripts/betsheet_schedule.json); the frozen releases are regular-season only")
            continue
        if board is None and not priced_games(Path(quotes_csv), "NBA", slate) and not any(
                nba_partial.paired(_read_rows(Path(quotes_csv)), slate)):
            # A future date can be listed before any market has paired prices.
            problems[slate] = "NO_PRICED_GAME: no paired pregame market on this date"
            continue
        sdir = run_dir / "slates" / slate
        prev = previous_lookup(out_root, slate, run_id)
        try:
            m = run_nba_daily(slate, quotes_csv, out_root, scoring_db, board=board, now=started,
                              run_dir=sdir, previous_dir=prev, **daily_kwargs)
        except PipelineError as exc:
            problems[slate] = str(exc)
            continue
        except Exception as exc:  # noqa: BLE001 - one date's scorer failure never discards the dates already sealed
            problems[slate] = f"SCORER_FAILED: {type(exc).__name__}: {str(exc)[-300:]}"
            continue
        slates[slate] = {"dir": f"slates/{slate}", "manifest_sha256": run_archive._sha(sdir / "manifest.json"),
                         "previous": str(prev) if prev else None, "rows": m["outputs"]["rows"],
                         "sheet_status": m["outputs"]["sheet_status"],
                         "v1": (m["outputs"].get("v1") or {}).get("rows")}
        acct = sdir / "inputs" / "context" / "accounts.json"     # the accounts import this slate used (archived)
        if acct.is_file():
            cov = (json.loads(acct.read_text(encoding="utf-8")).get("exposure") or {}).get("coverage_to")
            if cov:
                current_to.add(cov)
        if (sdir / "betsheet_v1.csv").is_file():
            srows = _read_rows(sdir / "betsheet_v1.csv")
            rows += srows
            removed += off_board_removed(srows, previous_positive_view(prev) if prev else None)
    if not slates:
        raise PipelineError("no date could be scored: " + "; ".join(f"{d}: {e}" for d, e in problems.items()))
    manifest = {"pipeline": PIPELINE_ID, "sport": "NBA", "run_id": run_id, "run_date_ct": today,
                "started_utc": started.isoformat(), "code_commit": git_commit(), "environment": runtime_environment(),
                "dates": sorted(slates), "slates": slates, "dates_not_scored": problems,
                "capture": str(quotes_csv) if board is None else None}
    if rows:
        manifest["sheet"] = write_sheet_outputs(run_dir, rows, removed, {
            "run_id": run_id, "dates": sorted(slates),
            # every slate of a run reads the same accounts import; the latest cutoff if they ever differ
            "pnl_current_to_utc": max(current_to, key=lambda v: datetime.fromisoformat(v.replace("Z", "+00:00")))
            if current_to else None})
    (run_dir / "manifest.json").write_bytes(json.dumps(manifest, indent=2, default=str).encode("utf-8"))
    manifest["archive_sha256"] = run_archive.seal(run_dir, started)
    return {**manifest, "run_dir": str(run_dir)}


__all__ = ["PIPELINE_ID", "RUNS", "previous_for_slate", "run_nba_board"]
