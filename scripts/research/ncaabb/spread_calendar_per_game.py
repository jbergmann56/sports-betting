"""M7e. Separate conditional loss differences from confidence-change frequency."""
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_confidence as a
from scripts.research.ncaabb.spread_calendar_sensitivity import summarize
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "weekly", "omissions")


def split(total, nt, na, toward, away):
    """Inputs are counts and summed loss changes over shared sampled weeks."""
    require(((nt > 0) & (na > 0) & (total >= nt+na)).all(), "missing or overlapping groups")
    p, q = nt/total, na/total
    t, u = toward/nt, away/na
    equal = (p+q)*(t-u)/2
    imbalance = (p-q)*(t+u)/2
    population = (toward-away)/total
    a.cv.match(equal+imbalance, population)
    return pd.DataFrame(dict(toward=t, away=u, per_game=t-u, equal=equal,
                             imbalance=imbalance, population=population))


def weekly(h, grid):
    require(h.index.is_unique and grid.is_unique and h.week.isin(grid).all(), "calendar")
    labels = a.groups(h)
    rows = pd.DataFrame(dict(n=1, nt=labels.eq("toward").astype(int),
                             na=labels.eq("away").astype(int)))
    for score in ("brier", "log"):
        def loss(p):
            return (p-h.y)**2 if score == "brier" else -np.log(p.where(h.y == 1, 1-p))
        d = loss(h.broader)-loss(h.v4)
        require(np.isfinite(d).all(), "nonfinite score")
        rows[score+"_t"] = d*rows.nt
        rows[score+"_a"] = d*rows.na
    return rows.groupby(h.week).sum().reindex(grid, fill_value=0)


def analyze(package, repo=Path(".")):
    g, grids, _ = a.cohort(package, repo)
    ref = repo / "docs/research/implementations/2026-12-29-ncaabb-22"
    old = pd.read_csv(str(ref)+"-effects.csv").set_index(["year", "term"])
    omit = pd.read_csv(str(ref)+"-omissions.csv", parse_dates=["week"]).set_index(["year", "week"])
    rng = np.random.default_rng(27052025)
    effects, blocks, deletions = [], [], []
    for year in range(2022, 2026):
        grid = grids[year]
        draws = rng.integers(21, size=(10000, 21))
        if year == 2022:
            continue
        h = a.k.m.checked(g[g.season == year])
        w = weekly(h, grid)
        blocks.append(w.assign(year=year, week=grid))
        mat = w.to_numpy()
        full = mat.sum(axis=0)
        s = pd.DataFrame(np.vstack([full, mat[draws].sum(axis=1), full-mat]), columns=w.columns)
        # Reconcile every draw against M7a using its original contribution calculation.
        baseline, _ = a.values(h, grid, draws)
        for score in ("brier", "log"):
            t = split(s.n, s.nt, s.na, s[score+"_t"], s[score+"_a"])
            a.cv.match(t.population, baseline[score+"_contrast"])
            a.cv.match(t.toward*s.nt/s.n, baseline[score+"_toward"])
            a.cv.match(t.away*s.na/s.n, baseline[score+"_away"])
            a.cv.match(t.population.tail(21), omit.loc[year].loc[grid, score+"_contrast"])
            deletions.append(t.tail(21).assign(year=year, score=score, week=grid))
            for term in t:
                stats = summarize(t[term].to_numpy())
                if term == "population":
                    a.cv.match([stats[k] for k in ("estimate", "low", "high")],
                               old.loc[(year, score+"_contrast"), ["estimate", "low", "high"]].to_numpy(float))
                effects.append(dict(year=year, score=score, term=term, **stats))
    return (pd.DataFrame(effects), pd.concat(blocks, ignore_index=True),
            pd.concat(deletions, ignore_index=True))
