"""M9a. Exact Brier movement terms on M7g's shared weeks."""
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_cell_loss as loss
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "weeks", "omissions")
TERMS = ("linear", "squared", "total")


def check(a, b):
    np.testing.assert_allclose(a, b, rtol=0, atol=1e-12, equal_nan=False)


def terms(z):
    p, q, y = z.v4, z.broader, z.y
    require(z.index.is_unique and y.isin([0, 1]).all() and z.reduced.dtype == bool
            and ((p > 0) & (p < 1) & (q > 0) & (q < 1) & (p != q)
                 & ((p-.5)*(q-.5) > 0)).all(), "invalid game")
    require(z.reduced.eq((p-.5).abs() > (q-.5).abs()).all(), "direction")
    d = q-p
    a = pd.DataFrame(dict(linear=2*(p-y)*d, squared=d*d, total=(q-y)**2-(p-y)**2))
    check(a.linear+a.squared, a.total)
    return a


def blocks(z, grid):
    require(grid.is_unique and z.week.isin(grid).all() and z.week.notna().all(), "calendar")
    a = terms(z)
    w = pd.DataFrame(index=grid)
    for key, mask in (("t", z.reduced), ("a", ~z.reduced)):
        g = a[mask].groupby(z.week[mask])
        w["n_"+key] = g.size().reindex(grid, fill_value=0)
        w = w.join(g.mean().add_suffix("_"+key)).fillna(0)
    require((w.n_t.gt(0) == w.n_a.gt(0)).all(), "one-sided week")
    w["mass"] = w.n_t*w.n_a/(w.n_t+w.n_a).clip(lower=1)
    return w


def estimates(w, freq):
    require(np.isfinite(freq).all() and (freq >= 0).all(), "counts")
    weighted = freq*w.mass.to_numpy()
    den = weighted.sum(axis=1)
    require((den > 0).all(), "empty draw")
    v = {}
    for term in TERMS:
        for side in ("t", "a"):
            v[side, term] = (weighted@w[term+"_"+side].to_numpy())/den
        v["contrast", term] = v["t", term]-v["a", term]
    for side in ("t", "a", "contrast"):
        check(v[side, "linear"]+v[side, "squared"], v[side, "total"])
    return v


def analyze(package, repo=Path(".")):
    effects, weeks, omissions = [], [], []
    for year, z, grid, freq, ref in loss.cohort(package, repo):
        w = blocks(z, grid)
        v = estimates(w, freq)
        direct = loss.estimates(loss.blocks(z, grid, "brier", False), freq)
        check(v["contrast", "total"], ref["brier"])
        for key in ("t", "a"):
            check(v[key, "total"], direct["delta_"+key])
        for (side, term), values in v.items():
            effects.append(dict(year=year, group=side, term=term,
                                **loss.fixed.f.stats(values)))
        weeks.append(w.rename_axis("week").reset_index().assign(year=year))
        omissions.append(pd.DataFrame({s+"_"+k: a[-len(grid):] for (s, k), a in v.items()})
                         .assign(week=grid, year=year))
    return (pd.DataFrame(effects), pd.concat(weeks, ignore_index=True),
            pd.concat(omissions, ignore_index=True))
