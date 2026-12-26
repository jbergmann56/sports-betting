"""Pure NCAABB season-week arithmetic shared by the manual and capture feature paths.

Berg confirmed on 2026-12-23 (``docs/sports/ncaabb.md``) that ``season_week`` is
``1 + whole weeks since the season's first scheduled game``. For the current 2027
season (6154-row schedule, SHA ``e5bf6266...04c0a``) that game is on 2026-11-01 in
both UTC and Central, so week 8 -- V4's early/late cutover -- begins 2026-12-20.

No I/O, pandas or numpy here, so the optional-dependency-free manual path can import
it. This is a calendar convention, not an original WEEK code, and approves nothing.
"""
from __future__ import annotations

from datetime import date, datetime

DAYS_PER_WEEK = 7
SEASON_2027_START = date(2026, 11, 1)


def _as_date(value: object, what: str) -> date:
    if not isinstance(value, date) or isinstance(value, datetime):
        raise ValueError(f"{what} must be a datetime.date")
    return value


def season_week(day: date, season_start: date) -> int:
    """``1 + whole weeks`` from ``season_start`` to ``day``; earlier days are refused."""
    day = _as_date(day, "day")
    season_start = _as_date(season_start, "season_start")
    elapsed = (day - season_start).days
    if elapsed < 0:
        raise ValueError(f"{day} precedes the season's first scheduled game {season_start}")
    return 1 + elapsed // DAYS_PER_WEEK
