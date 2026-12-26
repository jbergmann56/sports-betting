"""M3b. Brier components at the predeclared common spread price mix."""
from pathlib import Path
import hashlib

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_price_mix as mix
from scripts.research.ncaabb.spread_price_mix import KEYS, WEIGHTS, require, verified

TERMS = ("mean_gap_sq", "gap_variance", "mean_alignment", "centered_alignment",
         "gap_sq", "alignment", "mean_part", "centered_part", "excess_brier")


def components(g, rng):
    weeks = sorted(g.week.unique())
    require(len(weeks) == 22, "week coverage")
    # Index zero is the observed sample. Later rows use common week draws for both strata.
    ix = rng.integers(len(weeks), size=(10000, len(weeks)))
    counts = np.zeros((10001, len(weeks)), dtype=int)
    counts[0] = 1
    np.add.at(counts, (np.arange(1, 10001)[:, None], ix), 1)
    out = []
    for mask in (g.equal, ~g.equal):
        part = g[mask]
        r = part.y-part.market
        forecasts = []
        for key in KEYS:
            d = part[key]-part.market
            stats = pd.DataFrame(dict(n=1, d=d, r=r, dd=d*d, dr=d*r))
            weekly = stats.groupby(part.week).sum().reindex(weeks, fill_value=0)
            totals = counts @ weekly.to_numpy()
            require((totals[:, 0] > 0).all(), "undefined stratum")
            md, mr, dd, dr = (totals[:, 1:]/totals[:, :1]).T
            a, b = md*md, dd-md*md
            c, e = -2*md*mr, -2*(dr-md*mr)
            forecasts.append(np.stack([a, b, c, e, dd, -2*dr, a+c, b+e, dd-2*dr], axis=-1))
        out.append(np.stack(forecasts, axis=1))
    return np.stack(out, axis=1)


def analyze(x, base, repo=Path(".")):
    prior = repo/"docs/research/implementations/2026-12-21-ncaabb-00-mix.csv"
    require(hashlib.sha256(prior.read_bytes()).hexdigest() ==
            "0f7a517e796de5637444de9310b34b95ca6e0f632efeeec757147034fd215985", "M3a digest")
    checkpoint = mix.analyze(x, base, repo)
    require(checkpoint.to_csv(index=False).encode() == prior.read_bytes(), "M3a repeat")
    rng = np.random.default_rng(27052025)
    check_rng = np.random.default_rng(27052025)
    years = {}
    for year, g in x.groupby("season"):
        parts = components(g, rng)
        pooled = np.einsum("s,dskt->dkt", WEIGHTS, parts)
        years[year] = np.concatenate([parts, pooled[:, None]], axis=1)
        control = mix.weekly(g, check_rng)[1][:, ::2]
        require(np.allclose(pooled[:, :, -1], control, atol=1e-12, rtol=0), "M3a draws")
    change = years[2023]-years[2022]
    require(np.allclose(change[..., :4].sum(axis=-1), change[..., -1], atol=1e-12, rtol=0),
            "component reconciliation")
    lo, hi = np.quantile(change[1:], [.025, .975], axis=0)
    rows = []
    for s, label in enumerate(("equal", "unequal", "fixed")):
        for k, key in enumerate(KEYS):
            for j, term in enumerate(TERMS):
                rows.append(dict(prices=label, forecast=key, component=term,
                                 season_2022=years[2022][0,s,k,j], season_2023=years[2023][0,s,k,j],
                                 change=change[0,s,k,j], lo=lo[s,k,j], hi=hi[s,k,j]))
    return pd.DataFrame(rows)
