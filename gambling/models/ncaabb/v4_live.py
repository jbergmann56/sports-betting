"""NCAABB V4: live (non-fixture) scoring path.

``v4_legacy.py`` deliberately stays bound to the Nov-1-2026 golden fixture (it exists to
prove the adapter maps V4's scored markets to the shared ``ScoreRow`` contract
correctly against a frozen, hash-checked day -- that is its whole job, and it should
keep doing only that). This module is the live counterpart: score a real capture
(``quotes.csv``, the shared six-sides-per-event format every sport's daily pipeline
produces) through the same unchanged frozen scorer, using the current-season SRS
feature generator built 2026-12-23 (``gambling.features.ncaabb_current_srs`` /
``ncaabb_feature_row``) in place of the fixture's one frozen day of inputs.

Reuses ``v4_legacy.adapt`` unchanged -- it only cares about scored-market rows and
quotes, not where they came from, so no re-implementation of the contract mapping.
"""
from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path
from typing import Optional

import pandas as pd

from gambling.config import PACKAGE_ROOT
from gambling.core.quotes import QuoteSide, from_capture_csv
from gambling.features.ncaabb_current_srs import load_schedule
from gambling.features.ncaabb_feature_row import build_feature_rows
from gambling.models.ncaabb.v4_legacy import CHAMPION, RELEASES, adapt

MODEL_PATH = PACKAGE_ROOT / "legacy_models" / "ncaabb_v4" / "NCAABB_V4_PRODUCTION_CANDIDATE.joblib"
SCORER_SCRIPT = PACKAGE_ROOT / "legacy_models" / "ncaabb_v4" / "score_ncaabb_v4.py"

__all__ = ["quotes_to_board", "run_score_ncaabb_v4", "score_live_capture", "feature_inputs_for_capture"]


def quotes_to_board(quotes: list[QuoteSide]) -> list[dict]:
    """Group one event's six ``QuoteSide`` rows into one board dict in the shape
    ``ncaabb_feature_row.build_feature_rows`` expects. Carries the real ``event_id``
    through as ``event_id`` so the resulting ``game_id`` round-trips cleanly through
    ``v4_legacy.adapt`` (which strips the ``BOVADA_`` prefix to recover it)."""
    by_event: dict[str, dict] = {}
    for q in quotes:
        if q.sport != "NCAABB":
            continue
        row = by_event.setdefault(q.event_id, dict(
            event_id=q.event_id, away_team=q.away, home_team=q.home,
            source="Bovada capture quotes.csv (v4_live.quotes_to_board)",
            tip_local=q.start_utc,  # tz-aware UTC ISO string; build_feature_rows handles both
                                    # this and bovada_paste.py's naive-Central-local strings.
        ))
        if q.market == "Spread":
            if q.side == "Away":
                row["away_spread"] = q.line
                row["spread_away_odds"] = q.american_odds
            else:
                row["home_spread"] = q.line
                row["spread_home_odds"] = q.american_odds
        elif q.market == "Moneyline":
            row["away_moneyline" if q.side == "Away" else "home_moneyline"] = q.american_odds
        elif q.market == "Total":
            row["total_line"] = q.line
            if q.side == "Over":
                row["over_odds"] = q.american_odds
            else:
                row["under_odds"] = q.american_odds
    return list(by_event.values())


def run_score_ncaabb_v4(inputs: pd.DataFrame, python_executable: Optional[str] = None,
                        model_path: Path = MODEL_PATH) -> list[dict]:
    """Run the unchanged frozen scorer (subprocess, so its own pinned scikit-learn==1.8.0
    environment applies) over ``inputs`` (a ``V4_scoring_inputs``-shaped frame) and
    return the scored-market rows as dicts.

    ``python_executable`` defaults to the current interpreter; pass the pinned-env
    interpreter explicitly when it differs (e.g. this repo's own sandboxed test runs).
    """
    with tempfile.TemporaryDirectory() as tmp:
        in_csv = Path(tmp) / "V4_scoring_inputs.csv"
        out_csv = Path(tmp) / "V4_scored_markets.csv"
        inputs.to_csv(in_csv, index=False)
        subprocess.run(
            [python_executable or sys.executable, str(SCORER_SCRIPT), str(in_csv),
             "--model", str(model_path), "--output", str(out_csv)],
            check=True, cwd=str(PACKAGE_ROOT),
        )
        with open(out_csv, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))


def feature_inputs_for_capture(
    quotes_csv: Path,
    current_schedule_path: Path,
    prior_schedule_path: Path,
    as_of_date: date,
    captured_utc: datetime,
    current_season_label: int,
    prior_season_label: int,
) -> pd.DataFrame:
    """The per-game feature row dataframe (SRS/OSRS/def-allowance, season_week, tip time
    source, etc.) ``score_live_capture`` builds and discards after scoring. Recomputed
    here, separately and additively, purely so a run can persist it for the standard
    sheet's NCAABB-addition columns (item C) without touching ``score_live_capture``'s
    existing, already-tested return shape. Deterministic and cheap (no network beyond the
    schedule loads the caller already did) -- not a second live capture."""
    quotes = [q for q in from_capture_csv(quotes_csv, sport="NCAABB")]
    board = quotes_to_board(quotes)
    current_schedule = load_schedule(current_schedule_path)
    prior_schedule = load_schedule(prior_schedule_path)
    result = build_feature_rows(
        board, current_schedule, prior_schedule, as_of_date, captured_utc,
        current_season_label=current_season_label, prior_season_label=prior_season_label,
    )
    return result.inputs


def score_live_capture(
    quotes_csv: Path,
    current_schedule_path: Path,
    prior_schedule_path: Path,
    as_of_date: date,
    captured_utc: datetime,
    current_season_label: int,
    prior_season_label: int,
    python_executable: Optional[str] = None,
    model_path: Path = MODEL_PATH,
) -> tuple[list[QuoteSide], list]:
    """Quotes and ``ScoreRow`` list for a real capture, scored through the unchanged
    frozen V4 scorer with today's current-season SRS ratings. Mirrors
    ``v4_legacy.score_frozen_board`` but for a live date instead of Nov 1."""
    quotes = [q for q in from_capture_csv(quotes_csv, sport="NCAABB")]
    board = quotes_to_board(quotes)
    current_schedule = load_schedule(current_schedule_path)
    prior_schedule = load_schedule(prior_schedule_path)
    result = build_feature_rows(
        board, current_schedule, prior_schedule, as_of_date, captured_utc,
        current_season_label=current_season_label, prior_season_label=prior_season_label,
    )
    scored = run_score_ncaabb_v4(result.inputs, python_executable, model_path) if len(result.inputs) else []
    blocked = result.exceptions.rename(columns={"input_status": "input_status"}).to_dict("records")
    # adapt() expects blocked rows keyed by game_id with the same BOVADA_<event_id> shape as inputs.
    # The exceptions frame doesn't carry event_id directly here (board rows do); reattach it.
    board_by_name = {(b["away_team"], b["home_team"]): b.get("event_id") for b in board}
    for b in blocked:
        eid = board_by_name.get((b["away_team"], b["home_team"]))
        b["game_id"] = f"BOVADA_{eid}" if eid else b["game_id"]
    scores = adapt(scored, quotes, blocked)
    return quotes, scores
