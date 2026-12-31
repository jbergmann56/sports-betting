"""M8b. Outcome-blind common support and balance by week and fixed probability bins."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_overlap as a
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("coverage", "weeks", "cells", "profiles")
PIN = "cac9ac15b5dbe5a5ac38f48b6c94ba95b837ff75287cb8e326b6453b38330e5e"
BY = ["week", "start_bin", "move_bin"]


def assign(x, width=.5, offset=0.):
    """Left-closed bins. Keep unsupported rows with zero mass for accounting."""
    require(np.isfinite(width) and 0 <= offset < width, "invalid grid")
    require(len(x) and x.index.is_unique and x.week.notna().all() and
            x.reduced.dtype == bool, "invalid rows")
    z = x.copy()
    for k in ("start", "move"):
        require(z[k].between(0, 50).all(), "invalid probability distance")
        z[k+"_bin"] = np.floor((z[k]-offset)/width).astype(int)
    group = z.groupby(BY).reduced
    z["nt"] = group.transform("sum")
    z["na"] = group.transform("size")-z.nt
    z["weight"] = np.where(z.reduced, z.na, z.nt)/(z.nt+z.na)
    return z


def tabulate(z):
    cells = z.groupby(BY).agg(nt=("nt", "first"), na=("na", "first")).reset_index()
    cells["mass"] = cells.nt*cells.na/(cells.nt+cells.na)
    cells["pairs"] = np.minimum(cells.nt, cells.na)
    for reduced, label in [(True, "t"), (False, "a")]:
        h = z[z.reduced == reduced]
        means = h.groupby(BY)[["start", "move"]].mean().add_suffix("_"+label)
        cells = cells.join(means, on=BY, validate="one_to_one")
    return cells


def summarize(c):
    shared = c[c.mass > 0]
    out = dict(weeks=c.week.nunique(), kept_weeks=shared.week.nunique(),
               occupied=len(c), shared=len(shared), pairs=c.pairs.sum())
    for k in ("nt", "na"):
        out[k] = c[k].sum()
        out["kept_"+k] = shared[k].sum()
    if shared.empty:
        return out
    w = shared.mass/shared.mass.sum()
    weekly = w.groupby(shared.week).sum()
    out.update(max_cell=w.max(), max_week=weekly.max(), effective_weeks=1/(weekly@weekly))
    for label in ("t", "a"):
        n = shared["n"+label]
        out["ess_"+label] = 1/((w*w)/n).sum()
        out["peak_"+label] = (w/n).max()
    for k in ("start", "move"):
        t, b = shared[k+"_t"], shared[k+"_a"]
        out.update({k+"_t": w@t, k+"_a": w@b, k+"_gap": w@(t-b),
                    k+"_abs_gap": w@abs(t-b)})
    return out


def cohort(package, repo=Path(".")):
    root = repo/"docs/research/implementations"
    baseline = root/"2026-12-30-ncaabb-22-weeks.csv"
    effects = root/"2026-12-30-ncaabb-04-effects.csv"
    inputs = root/"2026-12-30-ncaabb-02-weekly.csv"
    for f, digest in [(baseline, PIN), (effects, a.PIN), (inputs, a.g.f.PIN)]:
        require(sha256(f.read_bytes()).hexdigest() == digest, "changed reference")
    previous = pd.read_csv(baseline, parse_dates=["week"])
    fixed = pd.read_csv(effects).query("term == 'fixed'").set_index(["year", "score"])
    weekly = pd.read_csv(inputs, parse_dates=["week"])
    games, grids, _ = a.g.a.cohort(package, repo)
    for year in (2023, 2024, 2025):
        h = a.g.a.k.m.checked(games[games.season == year])
        grid = grids[year]
        w = weekly[weekly.year == year]
        require(pd.DatetimeIndex(w.week).equals(grid), "calendar")
        for score in ("brier", "log"):
            reg = a.g.regression(h, grid, np.ones((1, len(grid))), score, w)
            a.g.a.cv.match(reg[0], fixed.loc[(year, score), "estimate"])
        x = a.features(h[["week", "v4", "broader"]])
        x = x[x.week.isin(w.week[a.g.weights(w)[0]])]
        old = previous.query("year == @year and width == 0.5").set_index("week")
        yield year, x, old, grid


def profiles(z):
    """Count repeated forecast values on the retained population only."""
    v = z[z.weight > 0].copy()
    v[["start", "move"]] = v[["start", "move"]].round(9)
    return v.groupby(["start", "move", "reduced"], as_index=False).agg(
        games=("week", "size"), weeks=("week", "nunique"), mass=("weight", "sum"))


def analyze(package, repo=Path(".")):
    seasons, weeks, tables, counts = [], [], [], []
    rng = np.random.default_rng(27052025)
    rng.integers(21, size=(10000, 21))  # Preserve the 2022 draw position.
    for year, x, old, grid in cohort(package, repo):
        z = assign(x)
        counts.append(profiles(z).assign(year=year))
        c = tabulate(z)
        tables.append(c.assign(year=year))
        s = summarize(c)
        require(s["weeks"] == len(old) and len(grid) == 21, "week count")
        for week, group in c.groupby("week"):
            d = summarize(group)
            r = old.loc[week]
            require((d["nt"], d["na"]) == (r.nt, r.na) and d["pairs"] <= r.pairs and
                    d["kept_nt"] <= r.peer_t and d["kept_na"] <= r.peer_a, "M8a bounds")
            weeks.append(dict(year=year, week=week, **d))
        mask = grid.isin(c.week[c.mass > 0])
        draws = rng.integers(21, size=(10000, 21))
        seasons.append(dict(year=year, **s, peer_t=old.peer_t.sum(), peer_a=old.peer_a.sum(),
                            earlier_pairs=old.pairs.sum(), empty_draws=(~mask[draws].any(1)).sum(),
                            empty_deletions=(mask.sum()-mask == 0).sum()))
    return (pd.DataFrame(seasons), pd.DataFrame(weeks), pd.concat(tables, ignore_index=True),
            pd.concat(counts, ignore_index=True))
