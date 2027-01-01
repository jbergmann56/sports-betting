"""M9c. Center M9a's Brier linear term at a 50% forecast."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_brier_terms as brier
from scripts.research.ncaabb.spread_calendar_log_terms import PIN as M9A_PIN
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "weeks", "omissions")


def terms(z):
    original = brier.terms(z)
    d = z.broader - z.v4
    start = 2*(z.v4-.5)*d
    outcome = (1-2*z.y)*d
    require(start.lt(0).eq(z.reduced).all(), "starting term sign")
    # Independent orientation check. A reduction costs |d| when V4's side covers.
    covered = z.v4.gt(.5).eq(z.y.eq(1))
    brier.check(outcome, np.where(covered == z.reduced, d.abs(), -d.abs()))
    brier.check(start+outcome, original.linear)
    brier.check(start+original.squared, (z.broader-.5)**2-(z.v4-.5)**2)
    return pd.DataFrame(dict(start=start, outcome=outcome))


def blocks(z, grid):
    w = brier.blocks(z, grid)
    a = terms(z)
    for side, mask in (("t", z.reduced), ("a", ~z.reduced)):
        means = a[mask].groupby(z.week[mask]).mean().reindex(grid, fill_value=0)
        w = w.join(means.add_suffix("_"+side))
        brier.check(w["start_"+side]+w["outcome_"+side], w["linear_"+side])
    return w


def estimates(w, freq):
    v = brier.estimates(w, freq)
    weights = freq*w.mass.to_numpy()
    weights = weights/weights.sum(axis=1, keepdims=True)
    for term in ("start", "outcome"):
        for side in ("t", "a"):
            v[side, term] = weights@w[term+"_"+side].to_numpy()
        v["contrast", term] = v["t", term]-v["a", term]
    for side in ("t", "a", "contrast"):
        brier.check(v[side, "start"]+v[side, "outcome"], v[side, "linear"])
    return v


def analyze(package, repo=Path(".")):
    path = repo/"docs/research/implementations/2026-12-31-ncaabb-22-effects.csv"
    require(sha256(path.read_bytes()).hexdigest() == M9A_PIN, "M9a drift")
    old = pd.read_csv(path).set_index(["year", "group", "term"])
    effects, weeks, omissions = [], [], []
    for year, z, grid, freq, ref in brier.loss.cohort(package, repo):
        w = blocks(z, grid)
        v = estimates(w, freq)
        brier.check(v["contrast", "total"], ref["brier"])
        for (side, term), x in v.items():
            stats = brier.loss.fixed.f.stats(x)
            if term in brier.TERMS:
                for field, val in stats.items():
                    brier.check(val, old.loc[(year, side, term), field])
            effects.append(dict(year=year, group=side, term=term, **stats))
        weeks.append(w.rename_axis("week").reset_index().assign(year=year))
        omissions.append(pd.DataFrame({s+"_"+k: a[-len(grid):] for (s, k), a in v.items()})
                         .assign(week=grid, year=year))
    return pd.DataFrame(effects), pd.concat(weeks, ignore_index=True), pd.concat(omissions, ignore_index=True)
