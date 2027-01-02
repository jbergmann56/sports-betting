"""M5d.9. Equal opposing spread prices only, with a common sportsbook distribution."""
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_joint_mix as jm
from scripts.research.ncaabb import spread_reference_mix as rm
from scripts.research.ncaabb.spread_price_mix import require

KEYS = ("effects", "omissions", "coverage")
EQUAL = ("dk_equal", "other_equal")
COUNTS = np.array([[405, 1253], [139, 2326]])
WEIGHTS = COUNTS.sum(axis=0) / COUNTS.sum()


def summarize(joint, prior):
    _, _, weekly, coverage = joint
    reference, _, omissions = prior
    out = omissions[["season", "week", "all_books"]].copy()
    eq = weekly[weekly.group.isin(EQUAL)]
    counts = eq.groupby(["season", "week"]).games.sum()
    out["equal_games"] = counts.loc[pd.MultiIndex.from_frame(out[["season", "week"]])].to_numpy()
    require(len(eq) == 84 and (out.equal_games > 0).sum() == 24, "coverage")
    jm.cv.match(eq.market, .25*eq.games)
    idx = [jm.GROUPS.index(group) for group in EQUAL]
    rng = np.random.default_rng(27052025)
    annual = {}
    for i, year in enumerate(rm.YEARS):
        grid = out[out.season == year]
        shares, means, _, n = rm.season(weekly, grid, year, rng)
        jm.cv.match(n[idx], COUNTS[i])
        jm.cv.match(means[:, idx, 1], .25)
        observed = (means[:, idx] * shares[:, idx]).sum(axis=1)/shares[:, idx].sum(axis=1)
        fixed = (means[:, idx] * WEIGHTS[None, :, None]).sum(axis=1)
        pooled = (means * jm.WEIGHTS[None, :, None]).sum(axis=1)
        annual[year] = dict(equal_observed=observed, equal_fixed=fixed, pooled=pooled,
                            equal_minus_pooled=fixed-pooled)
    rows = []
    for method, baseline in annual[2022].items():
        later = annual[2023][method]
        delta = later-baseline
        jm.cv.match(delta[:, 0]-delta[:, 1], delta[:, 2])
        for j, term in enumerate(jm.TERMS):
            stats = rm.stats(delta[:, j])
            if method == "pooled":
                check = reference[(reference.method == method) & (reference.term == term)]
                jm.cv.match(check[["change", "lo", "hi"]].to_numpy(),
                            [stats["change"], stats["lo"], stats["hi"]])
                jm.cv.match(omissions[method+"_"+term], delta[rm.N+1:, j])
            row = dict(method=method, term=term, **stats)
            for name, mat in (("baseline", baseline), ("later", later)):
                row[name], row[name+"_lo"], row[name+"_hi"] = jm.bv.estimates(mat[:, j])
            out[method+"_"+term] = delta[rm.N+1:, j]
            rows.append(row)
        out[method+"_later_gap"] = later[rm.N+1:, 2]
    support = coverage[coverage.group.isin(EQUAL)].copy()
    support = support.drop(columns=["observed_share", "fixed_share", "multiplier", "fixed_contribution"])
    support["observed_share"] = support.games/support.groupby("season").games.transform("sum")
    support["fixed_share"] = support.group.map(dict(zip(EQUAL, WEIGHTS)))
    support["multiplier"] = support.fixed_share/support.observed_share
    require((support.unsupported == 0).all() and (support.min_omission > 0).all(), "missing book")
    return pd.DataFrame(rows), out, support


def analyze(package, repo=Path(".")):
    joint = jm.analyze(package, repo)
    prior = rm.summarize(joint)
    for keys, frames, hour in ((jm.KEYS, joint, "04"), (rm.KEYS, prior, "05")):
        for key, frame in zip(keys, frames, strict=True):
            path = repo/"docs/research/implementations"/f"2026-12-28-ncaabb-{hour}-{key}.csv"
            require(path.read_bytes() == frame.to_csv(index=False).encode(), "checkpoint mismatch")
    return summarize(joint, prior)
