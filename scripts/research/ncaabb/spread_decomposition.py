"""P2. Attribute frozen V4 spread Brier differences to season means and variation."""
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_probability import forecasts, require, sensitivity


def decompose(g, label):
    """Center by season once. Keep forecasts and centers fixed for all resamples."""
    by_season = g.groupby("season")
    require(by_season.prior.nunique().eq(1).all(), "baseline must be season-constant")
    center = by_season.v4.transform("mean")
    rate = by_season.y.transform("mean")
    variance = (g.v4-center)**2
    covariance = (g.v4-center)*(g.y-rate)
    mean_error = (center-rate)**2 - (g.prior-rate)**2
    scores = pd.DataFrame(dict(v4=(g.v4-g.y)**2, prior=(g.prior-g.y)**2,
                               center=(center-g.y)**2))
    # Differences of paired game losses preserve date variation in the bootstrap.
    delta = pd.DataFrame(dict(mean_term=scores.center-scores.prior,
                              within=scores.v4-scores.center, total=scores.v4-scores.prior))
    gap = (mean_error + variance - 2*covariance).mean() - delta.total.mean()
    require(abs(gap) < 1e-12 and abs(mean_error.mean()-delta.mean_term.mean()) < 1e-12,
            "Brier decomposition")
    row = dict(sample=label, games=len(g), dates=g.game_date.nunique(),
               first=g.game_date.min(), last=g.game_date.max(), covers=int(g.y.sum()),
               forecast_variance=variance.mean(), covariance=covariance.mean(),
               covariance_term=-2*covariance.mean(), reconstruction_error=gap)
    row.update(scores.mean().add_suffix("_brier").to_dict())
    row.update(delta.mean().to_dict())
    row.update(sensitivity(g, delta, np.random.default_rng(27052025)))
    return row


def analyze(package, repo=Path(".")):
    x, _, _ = forecasts(package)
    previous = pd.read_csv(repo/"docs/research/implementations/2026-12-20-ncaabb-00-spread.csv",
                           index_col="sample")
    groups = [("all", x)]
    for year, g in x.groupby("season"):
        groups.extend([(str(year), g), (f"omit_{year}", x[x.season.ne(year)])])
    # Descriptive missing-date sensitivity uses centers for the restricted sample.
    groups.append(("known_max", x[~x.missing_max]))
    results = pd.DataFrame([decompose(g, label) for label, g in groups])
    for r in results.itertuples():
        if r.sample.startswith("omit_"):
            target = previous.loc[r.sample[5:], "vs_prior_omit_brier"]
        else:
            prior = previous.loc[r.sample]
            require(r.games == prior.games and r.covers == prior.covers and r.dates == prior.dates,
                    "midnight membership counts")
            target = prior.vs_prior_brier
        require(abs(r.total-target) < 1e-12, "midnight Brier contrast")
    return results
