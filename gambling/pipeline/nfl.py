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
5. **Archive:** context, features and a seal over every file (:mod:`gambling.pipeline.nfl_archive`).

Two entry points share one core (migration step F2):

* :func:`run_nfl_week` scores a whole NFL week from any supported board (capture CSV, pasted pipe table, ChatGPT long
  quotes CSV, ``board.json``; see :mod:`gambling.pipeline.nfl_board`). It keeps per-game freshness and start-time
  provenance, excludes games already started at quote time (UNSCORED, with the reason) and writes one run folder.
* :func:`run_nfl_daily` is a thin wrapper: the games of one capture that start on a Central date.
"""
from __future__ import annotations

import csv
import json
from datetime import date as Date, datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.core.quotes import from_capture_csv
from gambling.models.base import UNSCORED, ScoreRow
from gambling.models.nfl import live
from gambling.models.nfl.rev2_legacy import (CHALLENGER, CHALLENGER_SLATE, CHAMPION, CHAMPION_SLATE,
                                             adapt_dual_sheet)
from gambling.pipeline import nfl_board
from gambling.pipeline.common import (VALIDATION_STATUS, PipelineError, central_date, finish, git_commit, git_dirty,
                                      new_run_dir, runtime_environment, sha, write_slate_capture)
from gambling.scoring.sheet import Authority, assemble, mark_new_vs_previous

PIPELINE_ID = "gambling.pipeline.nfl/3"
SHEET_RELEASES = (CHAMPION_SLATE, CHALLENGER_SLATE, CHAMPION, CHALLENGER)
# feature cutoff -> what each column group of that run's frozen sheet is recorded as
RUN_MAPPINGS = {
    live.CUTOFF_SLATE: ((CHAMPION_SLATE, "champion", "CHAMPION"), (CHALLENGER_SLATE, "challenger", "CHALLENGER")),
    live.CUTOFF_FROZEN: ((CHAMPION, "champion", "SHADOW"), (CHALLENGER, "challenger", "SHADOW")),
}
UNVERIFIED_KICKOFF_REASON = ("KICKOFF_NOT_INDEPENDENTLY_VERIFIED: the only start time is the schedule's; a board or "
                             "capture start time is needed to cross-check it (shared-contract.md), so the game is not scored")
STARTED_REASON = ("STARTED_AT_QUOTE_TIME: the quote was read at or after the game's earliest known start; "
                  "pregame scoring only")


def _read_schedule(games_csv: Path) -> list[dict]:
    games_csv = Path(games_csv)
    if not games_csv.is_file():
        raise PipelineError(f"no NFL schedule at {games_csv}; run `python -m gambling nfl-schedule`")
    try:
        return live.read_games(games_csv)
    except live.NflInputError as exc:
        raise PipelineError(str(exc)) from exc


def run_nfl_week(week: Optional[int], board: Path, out_root: Path, scoring_db: Optional[Path], games_csv: Path,
                 as_of_utc: Optional[str] = None, authority: Optional[Authority] = None,
                 now: Optional[datetime] = None, _raw_override: Optional[Path] = None,
                 accounts_db: Optional[Path] = None, nfelo: Optional[dict] = None) -> dict:
    """Score a whole NFL week from one board file. ``week`` may be None for a capture (derived from the schedule);
    a pasted board needs it. ``as_of_utc`` is the user-asserted read time of a pasted board."""
    started = now or datetime.now(timezone.utc)
    games = _read_schedule(games_csv)
    board = Path(board)
    loaded = nfl_board.load_board(board, games=games, week=week, as_of_utc=as_of_utc)
    return _run(started, loaded, games, Path(games_csv), out_root, scoring_db, authority, now,
                f"{live.SEASON}-W{loaded['week']:02d}", Path(_raw_override or board), accounts_db, nfelo)


def run_nfl_daily(slate: str, quotes_csv: Path, out_root: Path, scoring_db: Optional[Path], games_csv: Path,
                  authority: Optional[Authority] = None, now: Optional[datetime] = None,
                  accounts_db: Optional[Path] = None, nfelo: Optional[dict] = None) -> dict:
    """The games of a capture that start on ``slate`` (Central), scored as one slice of their week."""
    started = now or datetime.now(timezone.utc)
    Date.fromisoformat(slate)
    quotes_csv, games_csv = Path(quotes_csv), Path(games_csv)
    games = _read_schedule(games_csv)
    try:
        quotes = live.coded(q for q in from_capture_csv(quotes_csv, sport="NFL") if central_date(q.start_utc) == slate)
    except live.NflInputError as exc:
        raise PipelineError(str(exc)) from exc
    if not quotes:
        raise PipelineError(f"capture has no NFL games starting on {slate} (Central)")
    board, _skipped = live.board_rows(quotes)
    if not board:
        raise PipelineError(f"no NFL game on {slate} has six offered pregame sides")
    try:
        week = live.week_of(games, [(r[0], r[1]) for r in board], slate)
    except live.NflInputError as exc:
        raise PipelineError(str(exc)) from exc
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        sliced = Path(tmp) / "slate_capture.csv"
        write_slate_capture(quotes_csv, "NFL", slate, sliced)
        loaded = nfl_board.load_board(sliced, games=games, week=week)
    return _run(started, loaded, games, games_csv, out_root, scoring_db, authority, now, slate, quotes_csv, accounts_db, nfelo)


def _previous_run(out_root: Path, label: str, run_id: str) -> Optional[dict]:
    """Latest earlier run for the same label (week, or slate date) that wrote both sheets."""
    base = Path(out_root) / "daily" / "NFL" / label
    earlier = sorted(p for p in base.iterdir() if p.is_dir() and p.name < run_id and (p / "betsheet.csv").is_file()
                     and (p / "betsheet_v1.csv").is_file()) if base.is_dir() else []
    if not earlier:
        return None
    out = {"run_dir": earlier[-1]}
    for key, name in (("rows", "betsheet.csv"), ("v1_rows", "betsheet_v1.csv")):
        with open(earlier[-1] / name, newline="", encoding="utf-8") as f:
            out[key] = list(csv.DictReader(f))
    return out


def _nfelo_baseline(nfelo: Optional[dict], quotes, week: int) -> Optional[dict]:
    """quote_id -> baseline for every quoted side; comparison only (nfelo never feeds the tier or sizing)."""
    if not nfelo:
        return None
    from gambling.models.nfl import nfelo as nf
    src = nfelo["source"]
    label = f"{nf.MODEL}@{(src.get('commit') or 'UNPINNED')[:12]}"
    out = {}
    for q in quotes:
        try:
            res = nf.baseline(nfelo["rows"].get((week, nf._code(q.away), nf._code(q.home))), q.market, q.side, q.line)
        except (KeyError, TypeError, ValueError):      # a blank or missing published value never stops the run
            res = dict(status="NFELO_VALUE_UNAVAILABLE")
        retrieved, start = src.get("retrieved_utc"), q.start_utc
        if res.get("p_win") is not None and not retrieved:
            res = dict(status="RETRIEVAL_TIME_UNKNOWN")
        elif res.get("p_win") is not None and retrieved >= start.replace("Z", "+00:00"):
            res = dict(status="NFELO_RETRIEVED_AFTER_KICKOFF")
        out[q.quote_id] = dict(source=label, **res)
    return out


def _run(started: datetime, loaded: dict, games: list[dict], games_csv: Path, out_root: Path,
         scoring_db: Optional[Path], authority: Optional[Authority], now: Optional[datetime], label: str,
         raw_path: Path, accounts_db: Optional[Path] = None, nfelo: Optional[dict] = None) -> dict:
    week = loaded["week"]
    wi = live.week_inputs(games, week)
    if wi["prev_complete"] != wi["prev_games"]:
        raise PipelineError(f"Week {week - 1} has {wi['prev_complete']}/{wi['prev_games']} final games before "
                            f"{wi['cutoff']} in the schedule file; refresh it (`nfl-schedule`) after the week ends")
    run_id, run_dir = new_run_dir(out_root, "NFL", label, started)
    inputs = run_dir / "inputs"
    raw_copy = inputs / ("board_raw" + raw_path.suffix.lower())
    raw_copy.write_bytes(raw_path.read_bytes())
    nfl_board.write_capture(loaded["rows"], inputs / "board_capture.csv")
    try:
        quotes = live.coded(from_capture_csv(inputs / "board_capture.csv", sport="NFL"))
    except live.NflInputError as exc:
        raise PipelineError(str(exc)) from exc
    per_game = loaded["per_game"]
    excluded = {eid: STARTED_REASON for eid, g in per_game.items() if g["started"]}
    excluded.update({eid: UNVERIFIED_KICKOFF_REASON for eid, g in per_game.items()
                     if not g["started"] and g["start_source"] == nfl_board.START_SCHEDULE})
    pre = [q for q in quotes if q.event_id not in excluded]
    board, skipped = live.board_rows(pre)
    if not board:
        raise PipelineError("no NFL game on the board is pregame with six offered sides: "
                            f"{len(excluded)} started at quote time, {len(skipped)} incomplete")
    live.write_board(board, inputs / "board.json")
    (inputs / "games_snapshot.csv").write_bytes(Path(games_csv).read_bytes())
    score_time = started.isoformat()
    on_board = {(r[0], r[1]) for r in board}
    board_quotes = [q for q in pre if (q.away, q.home) in on_board and q.event_id not in skipped]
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
        why = excluded.get(q.event_id) or (
            "INCOMPLETE_OR_NOT_PREGAME_BOARD: scorer needs six OFFERED_PREGAME sides" if q.event_id in skipped else None)
        if why:
            for rel in SHEET_RELEASES:
                scores.append(ScoreRow(rel, q.quote_id, UNSCORED, reason=why))
    if authority is None and scoring_db:
        authority = Authority.from_sqlite(str(scoring_db))
    previous = _previous_run(out_root, label, run_id)
    rows = mark_new_vs_previous(assemble(quotes, scores, authority, releases=list(SHEET_RELEASES)),
                                previous["rows"] if previous else None)
    as_of = sorted({q.quote_as_of_utc for q in quotes if q.quote_as_of_utc})
    fresh = {}
    for g in per_game.values():
        fresh[g["freshness"]] = fresh.get(g["freshness"], 0) + 1
    conflicts = {eid: g["start_conflict"] for eid, g in per_game.items() if g["start_conflict"]}
    manifest = {
        "pipeline": PIPELINE_ID, "validation_status": VALIDATION_STATUS, "sport": "NFL", "slate_date": label,
        "week": week, "run_id": run_id, "started_utc": started.isoformat(), "code_commit": git_commit(),
        "code_uncommitted_changes": git_dirty(), "environment": runtime_environment(),
        "releases": {"champion": CHAMPION_SLATE, "challenger": CHALLENGER_SLATE, "comparison": CHAMPION,
                     "comparison_challenger": CHALLENGER,
                     "driver": "frozen score.py with parameterized Week-10 literals (gambling.models.nfl.live)",
                     "runs": {k: {x: v[x] for x in ("driver_sha256", "sheet_sha256", "releases")}
                              for k, v in runs.items()}},
        "authority_source": str(scoring_db) if authority is not None and scoring_db else
        ("injected" if authority is not None else "NONE (no registry: sheet statuses cannot be production)"),
        "inputs": {
            "capture_quotes_csv": {"path": str(raw_path), "sha256": sha(raw_path),
                                   "quote_as_of_utc_min": as_of[0] if as_of else None,
                                   "quote_as_of_utc_max": as_of[-1] if as_of else None},
            "board": {"source_kind": loaded["source_kind"], "format": loaded["format"],
                      "user_asserted_as_of_utc": loaded["as_of_utc"],
                      "freshness_counts": dict(sorted(fresh.items())),
                      "games": {eid: {k: v for k, v in g.items() if k not in ("away", "home")}
                                for eid, g in per_game.items()},
                      "start_time_conflicts": conflicts,
                      "excluded_started": sorted(excluded), "excluded_reasons": dict(sorted(excluded.items())), "out_of_week_events": loaded["out_of_week_events"]},
            "board_json": {"sha256": sha(inputs / "board.json"), "games": len(board), "skipped_events": skipped,
                           "excluded_started_events": sorted(excluded)},
            "schedule": {"path": str(games_csv), "sha256": sha(inputs / "games_snapshot.csv"),
                         "source": live.NFLVERSE_GAMES_URL, "week": week, "slate_boundary": wi["cutoff"],
                         "prior_week_final": f"{wi['prev_complete']}/{wi['prev_games']}"},
        },
        "outputs": {"scorer_metadata": {k: v["scorer_metadata"] for k, v in runs.items()},
                    "games_quoted": len({q.event_id for q in quotes})},
    }
    from gambling.pipeline.nfl_v1 import write_v1
    from gambling.pipeline.nba_fullmarket import actual_attributable
    actual = None
    if accounts_db and Path(accounts_db).is_file():
        as_of_min = as_of[0] if as_of else None
        actual = actual_attributable(Path(accounts_db), Path(scoring_db) if scoring_db else None,
                                     settled_through_utc=as_of_min, sport="NFL")
        manifest["accounts"] = {"run_id": actual["run_id"], "attribution_status": actual["attribution_status"],
                                "nfl_placements_through": actual["coverage_last_placed_utc"],
                                "exposure": actual.get("exposure")}
    baseline = _nfelo_baseline(nfelo, quotes, week)
    manifest["inputs"]["nfelo"] = ({k: v for k, v in nfelo["source"].items()} | {"role": "EXTERNAL_BASELINE_NOT_AUTHORIZED"}
                                   if nfelo else "NONE_SUPPLIED")
    board_info = dict(manifest["inputs"]["board"], source_kind=loaded["source_kind"], raw_sha256=loaded["raw_sha256"])
    manifest["outputs"]["v1"] = write_v1(
        run_dir, rows, board=board_info, run_id=run_id, week=week, slate_boundary=wi["cutoff"],
        pairs={CHAMPION_SLATE: CHAMPION, CHALLENGER_SLATE: CHALLENGER},
        slate_releases={CHAMPION_SLATE, CHALLENGER_SLATE}, actual=actual, baseline=baseline,
        previous=previous["v1_rows"] if previous else None)
    manifest["previous_run"] = str(previous["run_dir"]) if previous else None
    from gambling.pipeline import nfl_archive, run_archive
    manifest["model_inputs"] = nfl_archive.store_features(
        run_dir, {cut: run_dir / "work" / cut.lower() / "scoring" for cut in RUN_MAPPINGS})
    if nfelo:
        manifest["inputs"]["nfelo_stored"] = nfl_archive.store_nfelo(run_dir, manifest["inputs"]["nfelo"])
    manifest["archive_context"] = run_archive.write_context(
        run_dir, rows=rows, actual=actual, retro=None, previous_run_dir=previous["run_dir"] if previous else None)
    out = finish(run_dir, rows, manifest, now)
    out["archive_sha256"] = run_archive.seal(run_dir, now)     # last: every file of the run, hashed
    return out
