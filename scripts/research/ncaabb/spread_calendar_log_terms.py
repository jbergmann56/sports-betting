"""M9b. Exact natural log loss terms using the same observations as M9a."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_brier_terms as brier
from scripts.research.ncaabb.spread_calendar_cell_loss import blocks as loss_blocks
from scripts.research.ncaabb.spread_calendar_cell_loss import cohort, estimates as direct
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "weeks", "omissions")
TERMS = ("linear", "remainder", "total")
PIN = "3dc0c23d4a9cb457046f4690a1e0e541e6327b7df79366fbbfaac30639ae7024"


def terms(z):
    brier.terms(z)  # Same outcome, side, direction and probability checks.
    p, q, y = z.v4, z.broader, z.y
    d = q-p
    linear = (p-y)*d/(p*(1-p))
    total = np.log(p.where(y == 1, 1-p))-np.log(q.where(y == 1, 1-q))
    # Relative change in the assigned probability of the realized outcome.
    u = (d/p).where(y == 1, -d/(1-p))
    remainder = u-np.log1p(u)
    require(np.isfinite(remainder).all() and (remainder >= 0).all(), "invalid remainder")
    brier.check(linear, -u)
    brier.check(remainder, total-linear)
    return pd.DataFrame(dict(linear=linear, remainder=remainder, total=total))


def blocks(z, grid):
    w = brier.blocks(z, grid)[["n_t", "n_a", "mass"]].copy()
    a = terms(z)
    for key, mask in (("t", z.reduced), ("a", ~z.reduced)):
        means = a[mask].groupby(z.week[mask]).mean().reindex(grid, fill_value=0)
        w = w.join(means.add_suffix("_"+key))
    return w


def estimates(w, freq):
    require(np.isfinite(freq).all() and (freq >= 0).all(), "counts")
    mass = freq*w.mass.to_numpy()
    den = mass.sum(axis=1)
    require((den > 0).all(), "empty draw")
    v = {}
    for term in TERMS:
        for key in ("t", "a"):
            v[key, term] = (mass@w[term+"_"+key].to_numpy())/den
        v["contrast", term] = v["t", term]-v["a", term]
    for key in ("t", "a", "contrast"):
        brier.check(v[key, "linear"]+v[key, "remainder"], v[key, "total"])
    return v


def analyze(package, repo=Path(".")):
    path = repo/"docs/research/implementations/2026-12-31-ncaabb-22-effects.csv"
    require(sha256(path.read_bytes()).hexdigest() == PIN, "M9a drift")
    old = pd.read_csv(path).set_index(["year", "group", "term"])
    effects, weeks, omissions = [], [], []
    for year, z, grid, freq, ref in cohort(package, repo):
        w = blocks(z, grid)
        v = estimates(w, freq)
        check_loss = direct(loss_blocks(z, grid, "log", False), freq)
        brier.check(v["contrast", "total"], ref["log"])
        for key in ("t", "a"):
            brier.check(v[key, "total"], check_loss["delta_"+key])
        prior = brier.estimates(brier.blocks(z, grid), freq)
        for (side, term), x in v.items():
            k = "squared" if term == "remainder" else term
            b = prior[side, k]
            for field, val in brier.loss.fixed.f.stats(b).items():
                brier.check(val, old.loc[(year, side, k), field])
            effects.append(dict(year=year, group=side, term=term,
                                **brier.loss.fixed.f.stats(x), brier_term=k, brier_estimate=b[0],
                                same_sign=np.sign(x[0]) == np.sign(b[0]),
                                omission_sign_matches=(np.sign(x[-21:]) == np.sign(b[-21:])).sum()))
        weeks.append(w.rename_axis("week").reset_index().assign(year=year))
        omissions.append(pd.DataFrame({s+"_"+k: a[-len(grid):] for (s, k), a in v.items()})
                         .assign(week=grid, year=year))
    return pd.DataFrame(effects), pd.concat(weeks, ignore_index=True), pd.concat(omissions, ignore_index=True)
