"""M3s. Separate global forecast and outcome means from game-level covariance."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_brier_components as m3r
from scripts.research.ncaabb.spread_price_mix import WEIGHTS, require
from scripts.research.ncaabb.spread_market_midpoint import match

PINS = {
    "effects": "76e73f2effafcbe8c79653d2e2b5e6efd0a843942a4e03ce8c7860b73130c4d6",
    "weekly": "83ca2837cf070de96575289a3c8668a8e7a062a8814b57ab25a317964fca4042",
    "omissions": "7a04868aa7e453a4b2cbbe405d9fed641ac005130cb9faa9a57e53e8d949532e",
}
TERMS = ["forecast", "cover_rate", "bias", "mean_product", "covariance_term", "alignment"]


def weekly(g):
    p = (g.v4 + .5)/2
    data = pd.DataFrame(dict(games=1, forecast=p, covers=g.y, covered_forecast=p*g.y,
                             week_start=g.week, prices=np.where(g.equal, "equal", "unequal")))
    keys = ["week_start", "prices"]
    grid = pd.MultiIndex.from_product([sorted(g.week.unique()), ["equal", "unequal"]], names=keys)
    return data.groupby(keys).sum().reindex(grid, fill_value=0).reset_index().assign(season=g.season.iloc[0])


def split(means):
    p, y, py = means.T
    level = 2*(p-.5)*(y-.5)
    cov = 2*(py-p*y)
    return np.column_stack([p, y, p-y, level, cov, level+cov])


def resample(table, draws):
    cells = table[["games", "forecast", "covers", "covered_forecast"]].to_numpy().reshape(22, 2, 4)
    total = cells.sum(axis=0)
    sums = np.concatenate([total[None], cells[draws].sum(axis=1), total-cells])
    n = sums[:, :, :1]
    require((n > 0).all(), "empty price group")
    # Combine moments before centering so between-price-group covariance is included.
    return dict(observed=split(sums[:, :, 1:].sum(axis=1)/n.sum(axis=1)),
                fixed=split(((sums[:, :, 1:]/n)*WEIGHTS[None, :, None]).sum(axis=1)))


def analyze(x, base, repo=Path(".")):
    prior = m3r.analyze(x, base, repo)
    for (key, digest), frame in zip(PINS.items(), prior, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-26-ncaabb-00-{key}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3r "+key)
    stats, blocks, omissions = [], [], []
    rng = np.random.default_rng(27052025)
    for year, g in x.groupby("season"):
        table = weekly(g)
        blocks.append(table)
        draws = rng.integers(22, size=(10000, 22))
        old = prior[1][prior[1].season == year].reset_index(drop=True)
        keys = ["week_start", "prices", "games"]
        require(table[keys].equals(old[keys]), "cohort mismatch")
        ref = m3r.resample(old, draws)
        for mix, values in resample(table, draws).items():
            match(values[:, -1], ref[mix][:, 1])
            for term, v in zip(TERMS, values.T, strict=True):
                lo, hi = np.quantile(v[1:10001], [.025, .975])
                d = v[10001:]
                stats.append(dict(season=year, mix=mix, term=term, estimate=v[0], lo=lo, hi=hi,
                                  negative=(d < 0).sum(), omit_min=d.min(), omit_max=d.max()))
            omissions.append(pd.DataFrame(values[10001:], columns=TERMS).assign(
                season=year, mix=mix, week_start=sorted(g.week.unique())))
    return pd.DataFrame(stats), pd.concat(blocks, ignore_index=True), pd.concat(omissions, ignore_index=True)
