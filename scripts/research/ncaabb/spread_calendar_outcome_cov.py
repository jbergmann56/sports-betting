"""M9d. Split the M9c outcome component within each week and direction."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_start_outcome as prior
from scripts.research.ncaabb.spread_calendar_brier_terms import check
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "weeks", "omissions")
PIN = "45f77c487a8691515ccb631f844b36ecad17d1fe8dd95b47a4e5eb55d2937262"
TERMS = ("means", "covariance", "outcome")


def components(g, sign):
    """Use +1 for reductions, -1 for increases. Population covariance, divisor n."""
    m = (g.broader-g.v4).abs().to_numpy()
    cover = g.v4.gt(.5).eq(g.y.eq(1)).to_numpy()
    c = np.where(cover, 1., -1.)
    means = sign*m.mean()*c.mean()
    cov = 0. if np.ptp(m) == 0 or np.ptp(c) == 0 else sign*np.mean((m-m.mean())*(c-c.mean()))
    check(means+cov, sign*np.mean(m*c))
    return dict(movement=m.sum(), covered_movement=m[cover].sum(),
                covers=cover.sum(), means=means, covariance=cov)


def blocks(z, grid):
    w = prior.blocks(z, grid)
    for side, mask, sign in (("t", z.reduced, 1), ("a", ~z.reduced, -1)):
        rows = {week: components(g, sign) for week, g in z[mask].groupby("week")}
        x = pd.DataFrame.from_dict(rows, orient="index").reindex(grid, fill_value=0)
        check(x.means+x.covariance, w["outcome_"+side])
        w = w.join(x.add_suffix("_"+side))
    return w


def estimates(w, freq):
    v = prior.estimates(w, freq)
    weights = freq*w.mass.to_numpy()
    weights = weights/weights.sum(axis=1, keepdims=True)
    for term in TERMS[:2]:
        for side in ("t", "a"):
            v[side, term] = weights@w[term+"_"+side].to_numpy()
        v["contrast", term] = v["t", term]-v["a", term]
    for side in ("t", "a", "contrast"):
        check(v[side, "means"]+v[side, "covariance"], v[side, "outcome"])
    return v


def analyze(package, repo=Path(".")):
    path = repo/"docs/research/implementations/2027-01-01-ncaabb-00-effects.csv"
    require(sha256(path.read_bytes()).hexdigest() == PIN, "M9c drift")
    old = pd.read_csv(path).set_index(["year", "group", "term"])
    effects, weeks, omissions = [], [], []
    for year, z, grid, freq, ref in prior.brier.loss.cohort(package, repo):
        w = blocks(z, grid)
        v = estimates(w, freq)
        check(v["contrast", "total"], ref["brier"])
        for (side, term), x in v.items():
            stats = prior.brier.loss.fixed.f.stats(x)
            if term not in TERMS[:2]:
                for field, val in stats.items():
                    check(val, old.loc[(year, side, term), field])
            if term in TERMS:
                effects.append(dict(year=year, group=side, term=term, **stats))
        weeks.append(w.rename_axis("week").reset_index().assign(year=year))
        omissions.append(pd.DataFrame({s+"_"+k: a[-len(grid):] for (s, k), a in v.items()
                                       if k in TERMS}).assign(week=grid, year=year))
    return pd.DataFrame(effects), pd.concat(weeks, ignore_index=True), pd.concat(omissions, ignore_index=True)
