"""Reconstruct the two dated SRS endpoints for the fixed January 2025 cohort."""
import hashlib
import io
import json
import zipfile

import numpy as np
import pandas as pd
from scipy.sparse import csc_matrix, diags
from scipy.sparse.linalg import spsolve


def _dated_srs(history):
    """Solve the archived weight-five margin equation using earlier games only."""
    teams = sorted(set(history.away_id) | set(history.home_id))
    index = {team: i for i, team in enumerate(teams)}
    adjacency = np.zeros((len(teams), len(teams)))
    margin = np.zeros(len(teams))
    priors = {}
    for game in history.itertuples():
        i, j = index[game.away_id], index[game.home_id]
        adjacency[i, j] += 1
        adjacency[j, i] += 1
        diff = game.away_score - game.home_score
        margin[i] += diff
        margin[j] -= diff
        for team, prior in ((game.away_id, game.away_prior_srs), (game.home_id, game.home_prior_srs)):
            if priors.setdefault(team, prior) != prior:
                raise ValueError("Inconsistent historical prior")
    prior = np.array([priors[t] for t in teams])
    matrix = diags(adjacency.sum(axis=1) + 5) - csc_matrix(adjacency)
    return dict(zip(teams, spsolve(matrix, margin + 5 * prior)))


def compare(package, manifest):
    """Return game-side residuals internally, without market or account data."""
    pins = json.loads(manifest.read_text())
    if hashlib.sha256(package.read_bytes()).hexdigest() != pins["external_package"]["sha256"]:
        raise ValueError("Package digest mismatch")
    with zipfile.ZipFile(package) as archive:
        master = None
        for source in pins["external_inputs"]:
            data = archive.read(package.stem + "/" + source["package_path"])
            if hashlib.sha256(data).hexdigest() != source["sha256"]:
                raise ValueError("Input digest mismatch")
            if source["package_path"].endswith("REBUILT_2021_2025.csv"):
                master = data
    columns = ["season", "game_id", "game_date", "model_week", "d1_vs_d1", "slope_reference_date"]
    for side in ("away", "home"):
        columns.extend(side + "_" + field for field in ("id", "score", "prior_srs", "srs_pregame", "srs_slope_28d"))
    games = pd.read_csv(io.BytesIO(master), usecols=columns, parse_dates=["game_date", "slope_reference_date"])
    season = games[games.d1_vs_d1 & games.season.eq(2025)]
    cohort = season[season.game_date.between("2025-01-05", "2025-01-18")]
    if len(cohort) != 681 or not cohort.game_id.is_unique or not cohort.model_week.isin([7, 8]).all():
        raise ValueError("Boundary cohort drift")
    if not (cohort.game_date - cohort.slope_reference_date).dt.days.eq(28).all():
        raise ValueError("Unexpected lag")
    dates = set(cohort.game_date) | set(cohort.slope_reference_date)
    ratings = {date: _dated_srs(season[season.game_date < date]) for date in dates}
    rows = []
    for game in cohort.itertuples():
        for side in ("away", "home"):
            team = getattr(game, side + "_id")
            current = ratings[game.game_date].get(team, np.nan)
            lag = ratings[game.slope_reference_date].get(team, np.nan)
            saved = getattr(game, side + "_srs_slope_28d")
            rows.append((game.model_week, side, saved, current - lag,
                         current - getattr(game, side + "_srs_pregame")))
    return pd.DataFrame(rows, columns=["week", "side", "saved", "change", "current_error"])
