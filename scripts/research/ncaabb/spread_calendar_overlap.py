"""M8a. Outcome-blind within-week comparisons of starting confidence and movement."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from scripts.research.ncaabb import spread_calendar_fixed_effects as g
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("coverage", "weeks")
WIDTHS = (.25, .5, 1.)
PIN = "5081a8abf3daf8c76d585ee22e049ea75b435f3258947a8f38ffefc99f4f50ef"


def features(frame):
    p, q = frame.v4, frame.broader
    require(frame.index.is_unique and p.between(0, 1).all() and q.between(0, 1).all(),
            "invalid probability or duplicate index")
    same = (p-.5)*(q-.5) > 0
    return pd.DataFrame(dict(week=frame.week, start=100*(p-.5).abs(),
                             move=100*(q-p).abs(), reduced=(q-.5).abs() < (p-.5).abs()
                             ))[same & p.ne(q)]


def compare(t, a, width):
    require(width >= 0 and all(z.ndim == 2 and z.shape[1] == 2 and len(z)
                               and np.isfinite(z).all() for z in (t, a)), "invalid groups")
    diff = np.abs(t[:, None, :]-a[None, :, :])
    edges = (diff <= width+1e-12).all(axis=2)
    assignment = maximum_bipartite_matching(csr_matrix(edges), perm_type="column")
    used = np.flatnonzero(assignment >= 0)
    require(len(set(assignment[used])) == len(used) and edges[used, assignment[used]].all(),
            "invalid matching")
    row = dict(width=width, nt=len(t), na=len(a), mass=len(t)*len(a)/(len(t)+len(a)),
               peer_t=edges.any(axis=1).sum(), peer_a=edges.any(axis=0).sum(),
               pairs=len(used), capacity=min(len(t), len(a)))
    row["closest"] = diff.max(axis=2).min()
    for j, key in enumerate(("start", "move")):
        marginal = diff[:, :, j] <= width+1e-12
        row[key+"_peers"] = marginal.any(axis=1).sum()+marginal.any(axis=0).sum()
        row[key+"_t"] = t[:, j].mean()
        row[key+"_a"] = a[:, j].mean()
    return row


def summarize(d):
    fields = ("nt", "na", "peer_t", "peer_a", "pairs", "capacity")
    result = {k: d[k].sum() for k in fields}
    result.update(closest=d.closest.min(), max_week_min=d.closest.max(),
                  start_peers=d.start_peers.sum(), move_peers=d.move_peers.sum(),
                  weeks=len(d), matched_weeks=(d.pairs > 0).sum(),
                  pair_share=2*d.pairs.sum()/(d.nt+d.na).sum())
    for key in ("start", "move"):
        t, a = d[key+"_t"], d[key+"_a"]
        for suffix, values in (("_t", t), ("_a", a), ("_gap", t-a), ("_abs_gap", abs(t-a))):
            result[key+suffix] = np.average(values, weights=d.mass)
        result[key+"_positive_weeks"] = int((t > a).sum())
    return result


def analyze(package, repo=Path(".")):
    root = repo/"docs/research/implementations"
    path = root/"2026-12-30-ncaabb-02-weekly.csv"
    prior = root/"2026-12-30-ncaabb-04-effects.csv"
    require(sha256(path.read_bytes()).hexdigest() == g.f.PIN and
            sha256(prior.read_bytes()).hexdigest() == PIN, "reference changed")
    weekly = pd.read_csv(path, parse_dates=["week"])
    ref = pd.read_csv(prior).query("term == 'fixed'").set_index(["year", "score"])
    games, grids, _ = g.a.cohort(package, repo)
    rows = []
    for year in (2023, 2024, 2025):
        h = g.a.k.m.checked(games[games.season == year])
        w = weekly[weekly.year == year]
        grid = grids[year]
        require(pd.DatetimeIndex(w.week).equals(grid), "calendar")
        for score in ("brier", "log"):
            reg = g.regression(h, grid, np.ones((1, len(grid))), score, w)
            g.a.cv.match(reg[0], ref.loc[(year, score), "estimate"])
        x = features(h[["week", "v4", "broader"]])
        for r in w[g.weights(w)[0]].itertuples():
            block = x[x.week == r.week]
            t, a = (block.loc[block.reduced == v, ["start", "move"]].to_numpy()
                    for v in (True, False))
            require((len(t), len(a)) == (r.nt, r.na), "group counts")
            for width in WIDTHS:
                rows.append(dict(year=year, week=r.week, **compare(t, a, width)))
    weeks = pd.DataFrame(rows)
    totals = pd.DataFrame([dict(year=y, width=b, **summarize(d))
                           for (y, b), d in weeks.groupby(["year", "width"])])
    require(((totals.nt+totals.na).groupby(totals.width).sum() == 5849).all(), "coverage")
    return totals, weeks
