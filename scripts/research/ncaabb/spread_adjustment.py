"""P7. Does V4's full segment adjustment align with broader forecast errors?"""
from pathlib import Path
import hashlib

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_week_blocks import DRAWS, SEED, checked_games, require


def summarize(g, label):
    d = g.v4 - g.broader
    r = g.y - g.broader
    terms = pd.DataFrame(dict(square=d*d, product=d*r, games=1))
    weekly = terms.groupby([g.season, g.week]).sum()
    require(weekly.games.sum() == len(g) and weekly.square.gt(0).all(), "week coverage")
    rng = np.random.default_rng(SEED)
    totals = np.zeros((DRAWS, 3))
    for _, season in weekly.groupby(level=0):
        v = season.to_numpy()
        for start in range(0, DRAWS, 100):
            ix = rng.integers(len(v), size=(100, len(v)))
            totals[start:start+100] += v[ix].sum(axis=1)
    sd2, sdr, n = totals.T
    require((sd2 > 0).all() and (n > 0).all(), "undefined ratio")
    lo, hi = np.quantile(sdr/sd2, [.025, .975])
    low, high = np.quantile((sd2-2*sdr)/n, [.025, .975])
    v4 = ((g.v4-g.y)**2).mean()
    broader = (r*r).mean()
    square = terms.square.mean()
    twice = 2*terms['product'].mean()
    error = abs((v4-broader)-(square-twice))
    require(error < 1e-12, "Brier identity")
    return dict(sample=label, games=len(g), dates=g.game_date.nunique(), weeks=len(weekly),
                first=g.game_date.min(), last=g.game_date.max(), covers=int(g.y.sum()),
                missing_max=int(g.missing_max.sum()), complete_prices=int(g.complete_price.sum()),
                mean_d2=square, twice_mean_dr=twice, beta=twice/(2*square), beta_lo=lo, beta_hi=hi,
                v4=v4, broader=broader, delta=v4-broader, delta_lo=low, delta_hi=high,
                identity_error=error)


def analyze(x, repo=Path(".")):
    g = x[x.fallback_level.eq("full_segment")]
    require(g.index.is_unique and len(g) == 14477 and g.week.nunique() == 65, "P5 primary sample")
    rows = [summarize(g, "pooled")]
    for year, sub in g.groupby("season"):
        rows.append(summarize(sub, str(year)))
        rows.append(summarize(g[g.season.ne(year)], f"omit_{year}"))
    result = pd.DataFrame(rows)
    # P6 reported the reverse contrast. Verify its point and both interval endpoints.
    path = repo/"docs/research/implementations/2026-12-20-ncaabb-05-blocks.csv"
    require(hashlib.sha256(path.read_bytes()).hexdigest() ==
            "2a43d66b8d8319427ec73a0421f16764a4c5bf88c44678cf85f5fe5cf91f877a", "P6 digest")
    p = pd.read_csv(path)
    ref = p[p.scope.eq("full") & p.subset.eq("original") & p.unit.eq("week") &
            p.reference.eq("v4") & p.metric.eq("brier")]
    require(len(ref) == 1 and np.allclose(result.loc[[0], ["delta", "delta_lo", "delta_hi"]],
            -ref[["delta", "hi", "lo"]].to_numpy(), atol=1e-12, rtol=0), "P6 comparison")
    return result
