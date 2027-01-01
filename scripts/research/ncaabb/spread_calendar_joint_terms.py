"""M9h. Attribute the M8i joint removal at the original 2025 weights."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_log_terms as log
from scripts.research.ncaabb import spread_calendar_outcome_cov as cov
from scripts.research.ncaabb.spread_calendar_brier_terms import check
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "weeks")
PIN = "d74cf9da4d437c5267f7c2952ed9b2b4ead2a21a4909f7727632665ebbefb4eb"
WEEK = pd.Timestamp("2025-01-13")
PROFILE = (.876129248, .554929915)


def masks(z):
    w = z.week.eq(WEEK)
    a = ~z.reduced & z.start.round(9).eq(PROFILE[0]) & z.move.round(9).eq(PROFILE[1])
    return dict(full=w | ~w, week=w, profile=a, overlap=w & a, week_only=w & ~a,
                profile_only=a & ~w, union=w | a, retained=~(w | a))


def contributions(z):
    """Signed numerator per game. Keep the entire week for all centering."""
    group = z.groupby("week").reduced
    n, t = group.transform("size"), group.transform("sum")
    require((t.gt(0) & t.lt(n)).all(), "unpaired week")
    weight = np.where(z.reduced, n-t, -t) / n
    b = log.brier.terms(z).join(cov.prior.terms(z))
    m = (z.broader-z.v4).abs()
    c = z.v4.gt(.5).eq(z.y.eq(1)).astype(float)*2-1
    sign = np.where(z.reduced, 1., -1.)
    by = [z.week, z.reduced]
    check(b.outcome, sign*m*c)
    b["means"] = sign*m.groupby(by).transform("mean")*c
    b["alt_means"] = sign*m*c.groupby(by).transform("mean")
    for prefix in ("", "alt_"):
        b[prefix+"covariance"] = b.outcome-b[prefix+"means"]
    b["outcome_minus_other"] = b.outcome-b.start-b.squared
    return {"brier": b.mul(weight, axis=0), "log": log.terms(z).mul(weight, axis=0)}


def stats(x, active):
    require(len(x) == 10022 and np.isfinite(x).all(), "invalid draws")
    lo, hi = np.quantile(x[1:10001], [.025, .975])
    omit = x[-21:][active]
    same = int((omit*x[0] > 0).sum())
    return dict(estimate=x[0], low=lo, high=hi, same_sign=same, active=len(omit),
                minimum=omit.min(), maximum=omit.max())


def analyze(package, repo=Path(".")):
    path = repo/"docs/research/implementations/2026-12-31-ncaabb-06-joint.csv"
    require(sha256(path.read_bytes()).hexdigest() == PIN, "M8i drift")
    old = pd.read_csv(path, parse_dates=["week"], float_precision="round_trip")
    ref = old[old.reversal].set_index("score", verify_integrity=True)
    year, z, grid, freq, baseline = next(r for r in log.cohort(package, repo) if r[0] == 2025)
    parts = masks(z)
    require([x.sum() for x in parts.values()] == [1977, 235, 449, 57, 178, 392, 627, 1350],
            "population drift")
    w = cov.blocks(z, grid)
    mass = w.mass.to_numpy()
    den = freq @ mass
    require((den > 0).all() and (mass > 0).sum() == 10, "calendar support")
    rows, weeks = [], []
    for score, terms in contributions(z).items():
        r = ref.loc[score]
        require(r.week == WEEK and not r.reduced and (r.start, r.move) == PROFILE, "target drift")
        model = cov if score == "brier" else log
        previous = model.estimates(model.blocks(z, grid), freq)
        v = {}
        for part, mask in parts.items():
            nums = terms[mask].groupby(z.week[mask]).sum().reindex(grid, fill_value=0.)
            games = z.week[mask].value_counts().reindex(grid, fill_value=0)
            weeks.append(nums.rename_axis("week").reset_index().assign(
                part=part, score=score, games=games.to_numpy(), mass=mass))
            values = (freq @ nums.to_numpy()) / den[:, None]
            for term, x in zip(nums.columns, values.T):
                v[part, term] = x
                rows.append(dict(score=score, part=part, games=mask.sum(), term=term,
                                 **stats(x, mass > 0)))
        for term in terms:
            f = v["full", term]
            if term != "outcome_minus_other":
                check(f, previous["contrast", term.removeprefix("alt_")])
            check(v["week", term]+v["profile", term]-v["overlap", term], v["union", term])
            check(v["week_only", term]+v["profile_only", term]+v["overlap", term],
                  v["union", term])
            check(f-v["union", term], v["retained", term])
        check(v["full", "total"], baseline[score])
        check([v[k, "total"][0] for k in ("full", "week", "profile", "overlap", "retained")],
              [r.full, r.week_term, r.profile_term, r.intersection, r.remainder])
        check(np.quantile(v["retained", "total"][1:10001], [.025, .975]), [r.low, r.high])
    return pd.DataFrame(rows), pd.concat(weeks, ignore_index=True)
