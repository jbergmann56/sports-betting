"""NCAABB bet sheets.

``build_frozen_sheet`` assembles the complete chronological sheet for the archived Nov 1
board: every quoted side x the V4 champion, with events the preparer blocked shown as
BLOCKED. See docs/betsheets/shared-contract.md and docs/sports/ncaabb.md.

``build_live_sheet`` is the live (any date) counterpart, added 2026-12-23: the same
unchanged frozen V4 scorer, but fed a real captured ``quotes.csv`` and the current-season
SRS ratings (``gambling.features.ncaabb_current_srs``) instead of the one frozen day.
"""
from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from typing import Optional

from gambling.models.ncaabb.v4_legacy import RELEASES, score_frozen_board
from gambling.scoring.sheet import Authority, assemble, mark_new_vs_previous


def build_frozen_sheet(authority: Optional[Authority], rerun_external: Optional[Path] = None,
                       previous=None) -> list[dict]:
    quotes, scores, _ = score_frozen_board(rerun_external)
    return mark_new_vs_previous(assemble(quotes, scores, authority, releases=list(RELEASES)), previous)


def build_live_sheet(
    quotes_csv: Path,
    current_schedule_path: Path,
    prior_schedule_path: Path,
    as_of_date: date,
    captured_utc: datetime,
    current_season_label: int,
    prior_season_label: int,
    authority: Optional[Authority] = None,
    python_executable: Optional[str] = None,
    model_path: Optional[Path] = None,
    previous=None,
) -> list[dict]:
    # Imported here, not at module level: v4_live needs pandas, and the contracts CI job
    # (openpyxl only) imports this package for build_frozen_sheet.
    from gambling.models.ncaabb.v4_live import MODEL_PATH, score_live_capture

    model_path = model_path or MODEL_PATH
    quotes, scores = score_live_capture(
        quotes_csv, current_schedule_path, prior_schedule_path, as_of_date, captured_utc,
        current_season_label, prior_season_label, python_executable, model_path,
    )
    return mark_new_vs_previous(assemble(quotes, scores, authority, releases=list(RELEASES)), previous)


__all__ = ["build_frozen_sheet", "build_live_sheet"]
