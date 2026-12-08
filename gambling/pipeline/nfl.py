"""NFL daily pipeline: capture -> board.json -> frozen REV2-CAL/W8 model via the week driver -> sheet.

1. **Quotes:** NFL games in the capture starting on the slate date (Central), team names mapped to
   nflverse codes. Events without six offered pregame full-game sides are on the sheet as UNSCORED.
2. **Schedule/results:** an nflverse ``games.csv`` (``python -m gambling nfl-schedule``), copied into the
   run folder and hashed. The board's games must be one regular-season week W; the run is BLOCKED
   unless every Week W-1 game is final.
3. **Scoring:** ``gambling.models.nfl.live.run_week_scorer`` (frozen score.py with only its Week-10
   literals parameterized; frozen model files), run twice (decision 2026-12-08):
   - SLATE_BOUNDARY features (all games before the first gameday of W) -> champion
     ``NFL_REV2_CAL_SLATE_20261208`` and challenger ``NFL_W8_FULL_SLOPE_SLATE_20261208`` (migration 0014);
   - FROZEN_ASOF_FALLBACK features (the archived script's snapshot fallback to 2026-10-27) -> the stale
     ``NFL_REV2_CAL_20261024`` and ``NFL_W8_FULL_SLOPE_20261026`` comparison columns (both SHADOW).
4. **Sheet/record:** as for NBA/NHL.
"""
from __future__ import annotations

import json
from datetime import date as Date, datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.core.quotes import from_capture_csv
from gambling.models.base import UNSCORED, ScoreRow
from gambling.models.nfl import live
from gambling.models.nfl.rev2_legacy import (CHALLENGER, CHALLENGER_SLATE, CHAMPION, CHAMPION_SLATE,
                                             adapt_dual_sheet)
from gambling.pipeline.common import (VALIDATION_STATUS, PipelineError, central_date, finish, git_commit,
                                      new_run_dir, sha)
from gambling.scoring.sheet import Authority, assemble, mark_new_vs_previous

PIPELINE_ID = "gambling.pipeline.nfl/2"
SHEET_RELEASES = (CHAMPION_SLATE, CHALLENGER_SLATE, CHAMPION, CHALLENGER)
# feature cutoff -> what each column group of that run's frozen sheet is recorded as
RUN_MAPPINGS = {
    live.CUTOFF_SLATE: ((CHAMPION_SLATE, "champion", "CHAMPION"), (CHALLENGER_SLATE, "challenger", "CHALLENGER")),
    live.CUTOFF_FROZEN: ((CHAMPION, "champion", "SHADOW"), (CHALLENGER, "challenger", "SHADOW")),
}


def run_nfl_daily(slate: str, quotes_csv: Path, out_root: Path, scoring_db: Optional[Path], games_csv: Path,
                  authority: Optional[Authority] = None, now: Optional[datetime] = None) -> dict:
    started = now or datetime.now(timezone.utc)
    Date.fromisoformat(slate)
    quotes_csv, games_csv = Path(quotes_csv), Path(games_csv)
    if not games_csv.is_file():
        raise PipelineError(f"no NFL schedule at {games_csv}; run `python -m gambling nfl-schedule`")
    try:
        games = live.read_games(games_csv)
        quotes = live.coded(q for q in from_capture_csv(quotes_csv, sport="NFL") if central_date(q.start_utc) == slate)
    except live.NflInputError as exc:
        raise PipelineError(str(exc)) from exc
    if not quotes:
        raise PipelineError(f"capture has no NFL games starting on {slate} (Central)")
    board, skipped = live.board_rows(quotes)
    if not board:
        raise PipelineError(f"no NFL game on {slate} has six offered pregame sides")
    try:
        week = live.week_of(games, [(r[0], r[1]) for r in board], slate)
    except live.NflInputError as exc:
        raise PipelineError(str(exc)) from exc
    wi = live.week_inputs(games, week)
    if wi["prev_complete"] != wi["prev_games"]:
        raise PipelineError(f"Week {week - 1} has {wi['prev_complete']}/{wi['prev_games']} final games before "
                            f"{wi['cutoff']} in the schedule file; refresh it (`nfl-schedule`) after the week ends")
    run_id, run_dir = new_run_dir(out_root, "NFL", slate, started)
    inputs = run_dir / "inputs"
    live.write_board(board, inputs / "board.json")
    (inputs / "games_snapshot.csv").write_bytes(games_csv.read_bytes())
    score_time = started.isoformat()
    on_board = {(r[0], r[1]) for r in board}
    board_quotes = [q for q in quotes if (q.away, q.home) in on_board and q.event_id not in skipped]
    scores, runs = [], {}
    for cut, mapping in RUN_MAPPINGS.items():
        res = live.run_week_scorer(run_dir / "work" / cut.lower(), inputs / "board.json",
                                   inputs / "games_snapshot.csv", week, wi["cutoff"], wi["prev_games"],
                                   feature_cutoff=cut)
        suffix = "" if cut == live.CUTOFF_SLATE else "_" + cut.lower()
        (run_dir / f"dual_model_bet_sheet{suffix}.csv").write_bytes(res["sheet_bytes"])
        scores += adapt_dual_sheet(res["rows"], board_quotes, score_time,
                                   res["metadata"].get("adjusted_reason") or "", mapping=mapping)
        runs[cut] = {"driver_sha256": res["driver_sha256"], "sheet_sha256": live._sha(res["sheet_bytes"]),
                     "releases": [m[0] for m in mapping], "scorer_metadata": res["metadata"]}
    for q in quotes:
        if q.event_id in skipped:
            for rel in SHEET_RELEASES:
                scores.append(ScoreRow(rel, q.quote_id, UNSCORED,
                                       reason="INCOMPLETE_OR_NOT_PREGAME_BOARD: scorer needs six OFFERED_PREGAME sides"))
    if authority is None and scoring_db:
        authority = Authority.from_sqlite(str(scoring_db))
    rows = mark_new_vs_previous(assemble(quotes, scores, authority, releases=list(SHEET_RELEASES)), None)
    as_of = sorted({q.quote_as_of_utc for q in quotes if q.quote_as_of_utc})
    manifest = {
        "pipeline": PIPELINE_ID, "validation_status": VALIDATION_STATUS, "sport": "NFL", "slate_date": slate,
        "run_id": run_id, "started_utc": started.isoformat(), "code_commit": git_commit(),
        "releases": {"champion": CHAMPION_SLATE, "challenger": CHALLENGER_SLATE, "comparison": CHAMPION,
                     "comparison_challenger": CHALLENGER,
                     "driver": "frozen score.py with parameterized Week-10 literals (gambling.models.nfl.live)",
                     "runs": {k: {x: v[x] for x in ("driver_sha256", "sheet_sha256", "releases")}
                              for k, v in runs.items()}},
        "authority_source": str(scoring_db) if authority is not None and scoring_db else
        ("injected" if authority is not None else "NONE (no registry: sheet statuses cannot be production)"),
        "inputs": {
            "capture_quotes_csv": {"path": str(quotes_csv), "sha256": sha(quotes_csv),
                                   "quote_as_of_utc_min": as_of[0] if as_of else None,
                                   "quote_as_of_utc_max": as_of[-1] if as_of else None},
            "board_json": {"sha256": sha(inputs / "board.json"), "games": len(board), "skipped_events": skipped},
            "schedule": {"path": str(games_csv), "sha256": sha(inputs / "games_snapshot.csv"),
                         "source": live.NFLVERSE_GAMES_URL, "week": week, "slate_boundary": wi["cutoff"],
                         "prior_week_final": f"{wi['prev_complete']}/{wi['prev_games']}"},
        },
        "outputs": {"scorer_metadata": {k: v["scorer_metadata"] for k, v in runs.items()}, "games_quoted": len({q.event_id for q in quotes})},
    }
    return finish(run_dir, rows, manifest, now)
