"""M3c. Locate the centered alignment change within and between calendar weeks."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_market_attribution as prior
from scripts.research.ncaabb.spread_market_attribution import KEYS, WEIGHTS, require, verified

TERMS = ("within", "between", "centered")
STRATA = ("equal", "unequal", "fixed")


def split(g, rng):
    weeks = sorted(g.week.unique())
    n = len(weeks)
    require(n == 22, "season weeks")
    # Observation, 10,000 joint draws and 22 deletions in chronological order.
    draws = rng.integers(n, size=(10000, n))
    freq = np.ones((10001+n, n), dtype=int)
    freq[1:10001] = 0
    np.add.at(freq, (np.arange(1, 10001)[:, None], draws), 1)
    freq[10001:] -= np.eye(n, dtype=int)
    strata = []
    for mask in (g.equal, ~g.equal):
        z = g[mask]
        r = z.y-z.market
        rows = []
        for key in KEYS:
            d = z[key]-z.market
            md = d.groupby(z.week).transform("mean")
            mr = r.groupby(z.week).transform("mean")
            stats = pd.DataFrame(dict(n=1, d=d, r=r, cross=md*mr, local=(d-md)*(r-mr)))
            weekly = stats.groupby(z.week).sum().reindex(weeks, fill_value=0)
            require(weekly.loc[weekly.n.eq(1), "local"].eq(0).all(), "singletons")
            totals = freq @ weekly.to_numpy()
            require((totals[:, 0] > 0).all(), "empty price group")
            a, b, ab, local = (totals[:, 1:]/totals[:, :1]).T
            within, between = -2*local, -2*(ab-a*b)
            rows.append(np.stack([within, between, within+between], axis=1))
        strata.append(np.stack(rows, axis=1))
    strata.append(WEIGHTS[0]*strata[0]+WEIGHTS[1]*strata[1])
    return weeks, np.stack(strata, axis=1)


def analyze(x, base, repo=Path(".")):
    path = repo/"docs/research/implementations/2026-12-21-ncaabb-01-components.csv"
    require(hashlib.sha256(path.read_bytes()).hexdigest() ==
            "520c42e99589505c317ca93ae03da092c0dd862b5761707a39cc80f3c727fffa", "M3b digest")
    require(prior.analyze(x, base, repo).to_csv(index=False).encode() == path.read_bytes(),
            "M3b replication")
    rng, ref_rng = (np.random.default_rng(27052025) for _ in range(2))
    calendar, values = [], {}
    for season, g in x.groupby("season"):
        weeks, arr = split(g, rng)
        ref = prior.components(g, ref_rng)[..., prior.TERMS.index("centered_alignment")]
        require(np.allclose(arr[:10001, :2, :, 2], ref, atol=1e-12, rtol=0), "M3b draws")
        values[season] = arr
        calendar.extend((season, week.date().isoformat()) for week in weeks)
    a, b = values[2022], values[2023]
    delta = b[:10001]-a[:10001]
    lo, hi = np.quantile(delta[1:], [.025, .975], axis=0)
    omitted = np.concatenate([b[0]-a[10001:], b[10001:]-a[0]])
    rows = []
    deletions = pd.DataFrame(calendar, columns=["season", "week_start"])
    for s, label in enumerate(STRATA):
        for k, key in enumerate(KEYS):
            for j, term in enumerate(TERMS):
                v = omitted[:, s, k, j]
                rows.append(dict(prices=label, forecast=key, term=term, season_2022=a[0,s,k,j],
                                 season_2023=b[0,s,k,j], change=delta[0,s,k,j], lo=lo[s,k,j],
                                 hi=hi[s,k,j], omit_min=v.min(), omit_max=v.max(),
                                 positive_omissions=int((v > 0).sum())))
                if label == "fixed":
                    deletions[key+"_"+term] = v
    return pd.DataFrame(rows), deletions
