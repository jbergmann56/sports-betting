"""M7a. Confidence attribution on M5's equal-game calendar, by season."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_validation as cv
from scripts.research.ncaabb import spread_equal_confidence as k
from scripts.research.ncaabb import spread_rating_phase as phase
from scripts.research.ncaabb.spread_week_blocks import checked_games, require

KEYS = ("effects", "support", "omissions")
GROUPS = ("toward", "away", "cross", "tie", "unchanged")
PINS = dict(coverage="de30e1cc26b363bea1afc63197a28f89e80cca426f08679c19f2b2c48148bca3",
            effects="59b2cab9e9031d6d8c47b5ddbb6a763755ca69ce10794330271edd4999798b8f")


def cohort(package, repo=Path(".")):
    refs = {}
    for key, digest in PINS.items():
        file = repo / f"docs/research/implementations/2026-12-27-ncaabb-22-{key}.csv"
        require(sha256(file.read_bytes()).hexdigest() == digest, "M5 reference")
        refs[key] = pd.read_csv(file)
    x = checked_games(package)
    priced = phase.cohort(package, x[x.complete_price.eq(True)])
    data, coverage, _ = cv.audit(package, priced[priced.phase == "current"])
    pd.testing.assert_frame_equal(coverage, refs["coverage"], atol=1e-12, rtol=0)
    h = data[data.eligible]
    g = x.loc[h.index].copy()
    require(g[["v4", "y", "week", "season"]].equals(h[["v4", "y", "week", "season"]]),
            "calendar join")
    g["model_week"] = h.model_week
    grids = {year: pd.DatetimeIndex(sorted(rows.week.unique()))
             for year, rows in data[~data.opening].groupby("season")}
    return g, grids, refs["effects"].query("term == 'brier'").set_index("year")


def groups(g):
    labels = k.prev.classify(g)
    toward, away = k.masks(g)
    labels.loc[toward] = "toward"
    labels.loc[away] = "away"
    require(labels.isin(GROUPS).all(), "partition")
    return labels


def values(g, grid, draws):
    labels = groups(g)
    require(g.week.isin(grid).all() and grid.is_unique, "calendar mismatch")
    results = []
    for score in ("brier", "log"):
        def loss(p):
            if score == "brier":
                return (p-g.y)**2
            return -np.log(p.where(g.y == 1, 1-p))

        old, new = loss(g.v4), loss(g.broader)
        delta = new-old
        row = pd.DataFrame(dict(n=1, v4=old, broader=new, change=delta))
        baseline = .25 if score == "brier" else np.log(2)
        row["v4_minus_half"] = old-baseline
        row["broader_minus_half"] = new-baseline
        for group in GROUPS:
            row[group] = delta.where(labels == group, 0.)
        row["contrast"] = row.toward-row.away
        a = row.groupby(g.week).sum().reindex(grid, fill_value=0)
        mat = a.to_numpy()
        total = mat.sum(axis=0)
        sums = np.vstack([total, mat[draws].sum(axis=1), total-mat])
        require((sums[:, 0] > 0).all(), "empty draw or deletion")
        tab = pd.DataFrame(sums[:, 1:]/sums[:, :1], columns=a.columns[1:])
        cv.match(tab.broader-tab.v4, tab.change)
        cv.match(tab[list(GROUPS)].sum(axis=1), tab.change)
        results.append(tab.add_prefix(score+"_"))
    return pd.concat(results, axis=1), labels


def analyze(package, repo=Path(".")):
    g, grids, ref = cohort(package, repo)
    rng = np.random.default_rng(27052025)
    effects, counts, omissions = [], [], []
    for year in range(2022, 2026):
        grid = grids[year]
        require(grid.equals(pd.date_range(grid.min(), periods=21, freq="W-MON")), "21 weeks")
        draws = rng.integers(21, size=(10000, 21))
        if year == 2022:
            continue
        h = k.m.checked(g[g.season == year])
        tab, labels = values(h, grid, draws)
        bounds = tab.iloc[1:10001].quantile([.025, .975])
        cv.match([tab.brier_v4.iloc[0], *bounds.brier_v4],
                 ref.loc[year, ["later", "later_lo", "later_hi"]].to_numpy(float))
        omit = tab.tail(21).reset_index(drop=True)
        sizes = h.groupby("week").size().reindex(grid, fill_value=0).to_numpy()
        omissions.append(omit.assign(year=year, week=grid, games_removed=sizes))
        for term in tab:
            low, high = bounds[term]
            negative = int((omit[term] < 0).sum())
            positive = int((omit[term] > 0).sum())
            effects.append(dict(year=year, term=term, estimate=tab[term].iloc[0], low=low,
                                high=high, negative=negative, positive=positive,
                                active_negative=int(((omit[term] < 0) & (sizes > 0)).sum()),
                                active_weeks=int((sizes > 0).sum()),
                                supported=None if term in ("brier_v4", "log_v4", "brier_broader", "log_broader")
                                else (high < 0 and negative == 21) or (low > 0 and positive == 21)))
        for group in GROUPS:
            q = h[labels == group]
            entry = dict(year=year, group=group, games=len(q), weeks=q.week.nunique(), covers=int(q.y.sum()))
            for name in ("v4", "broader"):
                p = q[name]
                entry[name+"_correct"] = int(((p-.5)*(q.y-.5) > 0).sum())
                entry[name+"_confidence"] = (.5+(p-.5).abs()).mean()
                entry[name+"_brier"] = ((p-q.y)**2).mean()
            counts.append(entry)
    return pd.DataFrame(effects), pd.DataFrame(counts), pd.concat(omissions, ignore_index=True)
