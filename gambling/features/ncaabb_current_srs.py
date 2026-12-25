"""NCAABB current-season SRS/OSRS/defensive-allowance ratings — the SAME ridge-graph
algorithm the frozen V4 scorer's Nov 1 2026 golden fixture used
(tests/golden/fixtures/NCAABB_V4_20261101/inputs/prepare_and_score.py::solve_season),
extended with a point-in-time cutoff so it can run for any date in the current season,
not just the one frozen fixture date.

Data source: the sportsdataverse ESPN men's college basketball schedule releases on
GitHub (`sportsdataverse/sportsdataverse-data`), fetched directly — not Bovada, not
Sports-Reference, not this repo's official_game_results (which has an NCAABB gap:
stalled 2026-12-05 while this GitHub feed is current through today). This feed is the
SAME source the original Nov 1 fixture used for its 2026 games (manifest.json:
"rating_source_url": ".../mbb_schedule_2026.csv" under the sportsdataverse naming
convention, where a season label is the year the season ENDS — so the 2026-27 season
is "2027").

D1 filtering: `home_conference_id`/`away_conference_id` not null. Verified against the
real current data: 365 distinct teams either season — matches the ~364 D1 roster size.
No separate guessed team list needed.

One deliberate approximation vs. the original: the original used a historical prior
(2025 season-end ratings reconstructed from `NCAABB_DB_CLEAN_REBUILT_2021_2025.csv`,
not available in this checkout) as the Bayesian anchor for the 2025-26 season-end
("prior25" -> "prior26" chain). This module instead bootstraps the 2025-26 season-end
ratings with a zero prior (same ridge weight=5, same algorithm, anchor value 0 instead
of a historical prior) and uses THAT as the anchor for the current 2026-27 ratings.
This is a one-season-deep approximation, not a different algorithm — flagged here
rather than silently assumed equivalent.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
from scipy.sparse import bmat, csc_matrix, diags
from scipy.sparse.linalg import spsolve

SCHEDULE_URL_TEMPLATE = (
    "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/"
    "espn_mens_college_basketball_schedules/mbb_schedule_{season}.csv"
)
PRIOR_RIDGE_WEIGHT = 5.0  # matches the original algorithm exactly


@dataclass(frozen=True)
class TeamRating:
    team_id: int
    srs: float
    osrs: float
    def_allowance: float


@dataclass(frozen=True)
class SeasonRatings:
    """A rating snapshot plus the scoring baseline it was solved with (the V4 scorer's
    own ``prior_scoring_baseline_per_team`` input needs the baseline alongside the
    per-team numbers, not just the ratings)."""

    ratings: dict[int, TeamRating]
    baseline_per_team: float


def infer_season_labels(as_of: date) -> tuple[int, int]:
    """(current_season_label, prior_season_label) for a slate date, in the sportsdataverse
    convention (a season label is the year it ENDS, so the 2026-27 season is 2027).
    NCAABB seasons run roughly November-April; July is a safely early cutover month with
    no real games played either side of it."""
    current = as_of.year + 1 if as_of.month >= 7 else as_of.year
    return current, current - 1


def schedule_url(season_label: int) -> str:
    """The sportsdataverse GitHub release URL for a season's schedule CSV -- readable
    directly by pandas.read_csv (GitHub is reachable; Bovada and ESPN are not, from this
    sandbox) as a default when no local copy is given."""
    return SCHEDULE_URL_TEMPLATE.format(season=season_label)


def load_schedule(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    df["game_date"] = pd.to_datetime(df["date"], utc=True)
    return df


def d1_final_games(df: pd.DataFrame, before: Optional[datetime] = None) -> pd.DataFrame:
    g = df[
        (df.status_type_name == "STATUS_FINAL")
        & df.away_conference_id.notna()
        & df.home_conference_id.notna()
    ].drop_duplicates("id").copy()
    if before is not None:
        g = g[g.game_date < before]
    return g


def solve_season(games: pd.DataFrame, prior: dict[int, tuple[float, float, float]], baseline: float):
    """Exact port of prepare_and_score.py::solve_season (frozen V4 Nov-1-2026 fixture)."""
    ids = sorted(set(games.away_id) | set(games.home_id))
    ix = {t: i for i, t in enumerate(ids)}
    n = len(ids)
    a = np.zeros((n, n))
    count = np.zeros(n)
    mov = np.zeros(n)
    scored = np.zeros(n)
    allowed = np.zeros(n)
    pr = np.array([prior.get(t, (0.0, 0.0, 0.0))[0] for t in ids])
    po = np.array([prior.get(t, (0.0, 0.0, 0.0))[1] for t in ids])
    pa = np.array([prior.get(t, (0.0, 0.0, 0.0))[2] for t in ids])
    for r in games.itertuples():
        i, j = ix[r.away_id], ix[r.home_id]
        a[i, j] += 1
        a[j, i] += 1
        count[i] += 1
        count[j] += 1
        mov[i] += r.away_score - r.home_score
        mov[j] += r.home_score - r.away_score
        scored[i] += r.away_score
        scored[j] += r.home_score
        allowed[i] += r.home_score
        allowed[j] += r.away_score
    deg = diags(count + PRIOR_RIDGE_WEIGHT)
    srs = spsolve(deg - csc_matrix(a), mov + PRIOR_RIDGE_WEIGHT * pr)
    comp = spsolve(
        bmat([[deg, csc_matrix(a)], [csc_matrix(a.T), deg]], format="csc"),
        np.r_[scored - baseline * count + PRIOR_RIDGE_WEIGHT * po, allowed - baseline * count + PRIOR_RIDGE_WEIGHT * pa],
    )
    return {t: (float(srs[i]), float(comp[i]), float(comp[n + i])) for t, i in ix.items()}


def season_end_ratings(season_schedule: pd.DataFrame) -> SeasonRatings:
    """A completed season's own final ratings, zero-prior bootstrap (see module
    docstring for why this is an approximation of the original historical anchor).
    Used both as (a) the "prior_srs/prior_osrs/prior_def_allowance" feature-row inputs
    for weeks < 8 of the following season, and (b) the ridge anchor that seeds that
    following season's in-season solve.
    """
    g = d1_final_games(season_schedule)
    baseline = (g.away_score.sum() + g.home_score.sum()) / (2 * len(g))
    ratings = solve_season(g, prior={}, baseline=baseline)
    return SeasonRatings(
        ratings={t: TeamRating(team_id=t, srs=v[0], osrs=v[1], def_allowance=v[2]) for t, v in ratings.items()},
        baseline_per_team=baseline,
    )


def current_season_ratings(
    prior_season_schedule: pd.DataFrame,
    current_season_schedule: pd.DataFrame,
    as_of_date: date,
) -> dict[int, TeamRating]:
    """Point-in-time current-season ratings as of ``as_of_date`` (exclusive — no lookahead).

    Back-compatible convenience wrapper around :func:`prior_and_current_ratings` that
    returns only the current-season (pregame) layer. Prefer
    :func:`prior_and_current_ratings` when both the prior-season and pregame layers are
    needed (e.g. building a V4 feature row, which requires both regardless of week).
    """
    return prior_and_current_ratings(prior_season_schedule, current_season_schedule, as_of_date).ratings


def prior_and_current_ratings(
    prior_season_schedule: pd.DataFrame,
    current_season_schedule: pd.DataFrame,
    as_of_date: date,
) -> SeasonRatings:
    """Both rating layers the V4 feature contract needs: the prior (completed) season's
    own final ratings (used as ``prior_srs`` etc., and as the in-season ridge anchor),
    and the current season's point-in-time pregame ratings as of ``as_of_date``
    (exclusive — no lookahead). Returns the CURRENT season's :class:`SeasonRatings`
    (ratings + baseline); call :func:`season_end_ratings` separately on
    ``prior_season_schedule`` for the prior-season-only layer a feature-row builder
    also needs.
    """
    prior_end = season_end_ratings(prior_season_schedule)

    cutoff = datetime(as_of_date.year, as_of_date.month, as_of_date.day, tzinfo=timezone.utc)
    g_current = d1_final_games(current_season_schedule, before=cutoff)
    baseline_current = (g_current.away_score.sum() + g_current.home_score.sum()) / (2 * len(g_current))
    current = solve_season(
        g_current,
        prior={t: (r.srs, r.osrs, r.def_allowance) for t, r in prior_end.ratings.items()},
        baseline=baseline_current,
    )
    return SeasonRatings(
        ratings={t: TeamRating(team_id=t, srs=v[0], osrs=v[1], def_allowance=v[2]) for t, v in current.items()},
        baseline_per_team=baseline_current,
    )


def games_played_before(schedule: pd.DataFrame, as_of_date: date) -> dict[int, int]:
    """Count of D1-vs-D1 final games each team has played strictly before
    ``as_of_date`` this season — the V4 contract's ``away/home_games_before``."""
    cutoff = datetime(as_of_date.year, as_of_date.month, as_of_date.day, tzinfo=timezone.utc)
    g = d1_final_games(schedule, before=cutoff)
    counts: dict[int, int] = {}
    for r in g.itertuples():
        counts[r.away_id] = counts.get(r.away_id, 0) + 1
        counts[r.home_id] = counts.get(r.home_id, 0) + 1
    return counts
