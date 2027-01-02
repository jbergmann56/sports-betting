"""M7h. Direct cross-season contrasts of M7g fixed-effect slopes."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_fixed_effects as g
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "omissions")
PINS = {"02-weekly": g.f.PIN,
        "04-effects": "5081a8abf3daf8c76d585ee22e049ea75b435f3258947a8f38ffefc99f4f50ef",
        "04-omissions": "206311a3a18e863663bed53d78e972f8c4ec23c07ab3962d82ef80bcb31a0075"}


def contrast(later, earlier, weeks=21):
    """Point, independent bootstrap draws, then one-at-a-time week omissions."""
    require(later.ndim == 1 and later.shape == earlier.shape and len(later) > weeks+1
            and weeks > 0, "invalid draw layout")
    require(np.isfinite(later).all() and np.isfinite(earlier).all(), "incomplete support")
    point = later[0]-earlier[0]
    draws = later[1:-weeks]-earlier[1:-weeks]
    # Hold the other season at its point estimate, never delete both weeks together.
    checks = np.r_[later[-weeks:]-earlier[0], later[0]-earlier[-weeks:]]
    lo_adj, lo, hi, hi_adj = np.quantile(draws, [.0125, .025, .975, .9875])
    agree = np.count_nonzero(checks*np.sign(point) > 0)
    return dict(later=later[0], earlier=earlier[0], shift=point, draws=len(draws),
                nonpositive=int(np.count_nonzero(draws <= 0)),
                low=lo, high=hi, low_adj=lo_adj, high_adj=hi_adj,
                deletions=len(checks), same_sign=agree, minimum=checks.min(),
                maximum=checks.max(), supported=agree == len(checks) and
                (lo_adj > 0 if point > 0 else hi_adj < 0)), checks


def analyze(package, repo=Path(".")):
    inputs = {}
    for key, digest in PINS.items():
        path = repo/f"docs/research/implementations/2026-12-30-ncaabb-{key}.csv"
        require(sha256(path.read_bytes()).hexdigest() == digest, key)
        inputs[key] = pd.read_csv(path, parse_dates=[] if key == "04-effects" else ["week"])
    weekly = inputs["02-weekly"]
    prior = inputs["04-effects"].query("term == 'fixed'").set_index(["year", "score"])
    omissions = inputs["04-omissions"].set_index(["year", "score", "week"]).sort_index()
    games, grids, _ = g.a.cohort(package, repo)
    rng = np.random.default_rng(27052025)
    estimates, calendars = {}, {}
    for year in range(2022, 2026):
        draws = rng.integers(21, size=(10000, 21))
        if year == 2022:
            continue
        w = weekly[weekly.year == year].reset_index(drop=True)
        grid = grids[year]
        require(pd.DatetimeIndex(w.week).equals(grid) and len(grid) == 21, "grid")
        calendars[year] = pd.DataFrame(dict(year=year, week=grid, informative=g.weights(w)[0]))
        h = g.a.k.m.checked(games[games.season == year])
        freq = np.vstack([np.ones(21), [np.bincount(d, minlength=21) for d in draws],
                          1-np.eye(21)])
        for score in ("brier", "log"):
            x = g.slope(w, freq, score)
            g.a.cv.match(x, g.regression(h, grid, freq, score, w))
            ref = prior.loc[(year, score), ["estimate", "low", "high"]].to_numpy(float)
            g.a.cv.match(np.r_[x[0], np.quantile(x[1:-21], [.025, .975])], ref)
            g.a.cv.match(x[-21:], omissions.loc[(year, score), "fixed"].loc[grid].to_numpy())
            estimates[year, score] = x

    rows, audit = [], []
    for base in (2024, 2023):
        calendar = pd.concat([calendars[2025], calendars[base]], ignore_index=True)
        for score in ("brier", "log"):
            stats, checks = contrast(estimates[2025, score], estimates[base, score])
            rows.append(dict(year=2025, base=base, score=score,
                             informative=calendar.informative.sum(), **stats))
            audit.append(calendar.assign(base=base, score=score, shift=checks))
    return pd.DataFrame(rows), pd.concat(audit, ignore_index=True)
