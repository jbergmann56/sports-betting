"""M4. Pooled within-week and price-group association on known-date spreads."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_opening_weights as m3z
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import WEIGHTS, require

PINS = {
    "effects": "9500381cc34525f99123eda503d2761eca4aece990cf9a79674a81d326009bd5",
    "omissions": "5f3e876617126ef46f547e25c7bbb44aed0cd733422b43adf14b15ac3e7e5a2d",
    "phase": "62f786f770cb4623f326de808bdeefe06b4f74edf95f0e4c7abaef0ccd22f376",
}
TERMS = ["correlation", "covariance", "forecast_sd", "outcome_sd",
         "forecast_variance", "outcome_variance"]


def weekly(g):
    require(g.week.nunique() == 22 and g.v4.between(0, 1).all()
            and g.y.isin([0, 1]).all(), "sample")
    keys = ["week", "equal"]
    means = g.groupby(keys)[["v4", "y"]].transform("mean")
    p, y = g.v4-means.v4, g.y-means.y
    z = g[keys].assign(games=1, cross=p*y, pp=p*p, yy=y*y)
    grid = pd.MultiIndex.from_product([sorted(g.week.unique()), [True, False]], names=keys)
    return z.groupby(keys).sum().reindex(grid, fill_value=0).reset_index()


def resample(table, draws):
    require(table.equal.tolist() == [True, False]*22, "price order")
    data = table[["games", "cross", "pp", "yy"]].to_numpy().reshape(22, 2, 4)
    full = data.sum(axis=0)
    totals = np.concatenate([full[None], data[draws].sum(axis=1), full-data])
    n, sums = totals[:, :, :1], totals[:, :, 1:]
    require((n > 0).all(), "empty stratum")
    moments = dict(observed=sums.sum(axis=1)/n.sum(axis=1),
                   fixed=((sums/n)*WEIGHTS[None, :, None]).sum(axis=1))
    out = {}
    for mix, values in moments.items():
        cov, vp, vy = values.T
        require((vp > 0).all() and (vy > 0).all(), "undefined correlation")
        sp, sy = np.sqrt(vp), np.sqrt(vy)
        r = cov/(sp*sy)
        require((np.abs(r) <= 1+1e-12).all(), "invalid correlation")
        out[mix] = np.column_stack([r, cov, sp, sy, vp, vy])
    return out


def analyze(x, base, repo=Path(".")):
    prior = m3z.m3y.analyze(x, base, repo)
    root = repo/"docs/research/implementations"
    for (name, digest), frame in zip(m3z.PINS.items(), prior, strict=True):
        data = (root/f"2026-12-26-ncaabb-22-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and frame.to_csv(index=False).encode() == data,
                "M3y "+name)
    for name, digest in PINS.items():
        data = (root/f"2026-12-26-ncaabb-23-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest, "M3z "+name)
    annual, blocks = {}, []
    rng = np.random.default_rng(27052025)
    for year, g in x.groupby("season"):
        draws = rng.integers(22, size=(10000, 22))
        table = weekly(g[~g.missing_max])
        blocks.append(table.assign(season=year))
        annual[year] = resample(table, draws)
        retained = m3z.samples(g, draws)[2]
        for mix, values in annual[year].items():
            match(-2*values[:, 1], retained[mix, "v4"][:, 1])
            match(-values[:, 1], retained[mix, "midpoint"][:, 1])
    stats, omissions = [], []
    for mix, a in annual[2022].items():
        b = annual[2023][mix]
        delta = np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])
        old = prior[0].query("mix == @mix and forecast == 'v4' and term == 'within_week_price'")
        match(-2*np.array([a[0,1], b[0,1], delta[0,1]]),
              old[["known_2022", "known_2023", "change"]].to_numpy().ravel())
        deleted = prior[1].query("mix == @mix and forecast == 'v4'")
        match(-2*delta[10001:, 1], deleted.within_week_price)
        for k, term in enumerate(TERMS):
            row = dict(mix=mix, term=term)
            for label, v in [("season_2022", a[:, k]), ("season_2023", b[:, k]),
                             ("change", delta[:, k])]:
                row[label] = v[0]
                row[label+"_lo"], row[label+"_hi"] = np.quantile(v[1:10001], [.025, .975])
            d = delta[10001:, k]
            stats.append(dict(**row, negative=(d < 0).sum(), omit_min=d.min(), omit_max=d.max()))
        out = deleted[["omitted_season", "omitted_week", "mix"]].copy()
        out[TERMS] = delta[10001:]
        omissions.append(out)
    return pd.DataFrame(stats), pd.concat(omissions, ignore_index=True), pd.concat(blocks, ignore_index=True)
