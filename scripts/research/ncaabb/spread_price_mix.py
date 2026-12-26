"""M3a. Standardize excess loss to the pooled equal/unequal spread-price mix."""
from pathlib import Path
import hashlib

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_market_sensitivity import verified, losses, require

WEIGHTS = np.array([8000, 2233])/10233
KEYS = ("v4", "broader", "half")
METRICS = ("brier", "logloss")


def weekly(g, rng):
    # Retain zero-count stratum weeks. Both strata use exactly the same draws.
    market = losses(g, "market")
    delta = pd.concat([(losses(g, k)-market).add_prefix(k+"_") for k in KEYS], axis=1)
    weeks = sorted(g.week.unique())
    require(len(weeks) == 22, "season week coverage")
    stats = []
    for mask in (g.equal, ~g.equal):
        part = delta[mask].assign(n=1).groupby(g.week).sum().reindex(weeks, fill_value=0)
        stats.append(part.to_numpy())
    values = np.stack(stats, axis=1)
    ix = rng.integers(len(weeks), size=(10000, len(weeks)))
    totals = np.concatenate([values.sum(axis=0, keepdims=True), values[ix].sum(axis=1)])
    counts = totals[:, :, -1:]
    require(counts[0].sum() == len(g) and counts[0].min() > 0, "stratum coverage")
    sums = totals[:, :, :-1]
    raw = sums.sum(axis=1)/counts.sum(axis=1)
    means = np.divide(sums, counts, out=np.full_like(sums, np.nan), where=counts > 0)
    common = (means*WEIGHTS[None, :, None]).sum(axis=1)
    return raw, common, means


def analyze(x, base, repo=Path(".")):
    prior = repo/"docs/research/implementations/2026-12-20-ncaabb-23-contrasts.csv"
    require(hashlib.sha256(prior.read_bytes()).hexdigest() ==
            "d12e7c808cf53d6d16333773affd8600c6a5c0adce0a13d3e14e4c50bbae34f2", "M3 digest")
    recorded = pd.read_csv(prior)
    require(x.index.is_unique and len(x) == 10233 and x.equal.sum() == 8000, "M3a cohort")
    rng = np.random.default_rng(27052025)
    annual = {}
    for year, g in x.groupby("season"):
        raw, common, means = annual[year] = weekly(g, rng)
        for j, key in enumerate(KEYS):
            ref = base[base.forecast.eq(key) & base['sample'].eq(year)].iloc[0]
            for k, metric in enumerate(METRICS):
                i = 2*j+k
                require(abs(raw[0, i]-ref[metric+"_delta"]) < 1e-12, "M2 loss")
                for h, label in enumerate(("equal", "unequal")):
                    old = recorded[recorded.forecast.eq(key) & recorded['sample'].eq(str(year)) &
                                   recorded.subset.eq(label)].iloc[0]
                    require(abs(means[0, h, i]-old[metric+"_delta"]) < 1e-12, "M3 loss")
    a, b, c = annual[2022]
    d, e, f = annual[2023]
    fixed = e-b
    raw = d-a
    components = (f-c)*WEIGHTS[None, :, None]
    require(np.allclose(components.sum(axis=1), fixed, atol=1e-12, rtol=0, equal_nan=True),
            "common mix identity")
    rows = []
    for j, key in enumerate(KEYS):
        for k, metric in enumerate(METRICS):
            i = 2*j+k
            row = dict(forecast=key, metric=metric, raw_2022=a[0,i], raw_2023=d[0,i],
                       fixed_2022=b[0,i], fixed_2023=e[0,i],
                       equal_contribution=components[0,0,i], unequal_contribution=components[0,1,i],
                       undefined=int((~np.isfinite(fixed[1:,i])).sum()))
            for name, diff in (("raw", raw), ("fixed", fixed), ("remainder", raw-fixed)):
                row[name] = diff[0,i]
                row[name+"_lo"], row[name+"_hi"] = np.nanquantile(diff[1:,i], [.025, .975])
            rows.append(row)
    return pd.DataFrame(rows)
