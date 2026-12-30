"""M7d. Paired sensitivity of later-year confidence attribution to week rules."""
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_confidence as a
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "coverage", "omissions")
TERMS = [s+"_"+t for s in ("brier", "log") for t in ("change", "contrast")]


def positions(g, grids, package):
    with ZipFile(package) as z:
        master = pd.read_csv(z.open("training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv"),
                             usecols=["game_id", "spread_bookmaker"], dtype=str)
    dk = master.set_index("game_id", verify_integrity=True).loc[g.index, "spread_bookmaker"]
    require(dk.notna().all() and g.index.is_unique, "missing book or duplicate")
    pos = pd.Series(0, index=g.index)
    for year in range(2022, 2026):
        grid = grids[year]
        require(grid.equals(pd.date_range(grid.min(), periods=21, freq="W-MON")), "grid")
        mask = g.season.eq(year)
        pos.loc[mask] = grid.get_indexer(g.week[mask])+1
    require(pos.between(1, 21).all(), "unknown week")
    # M5d.3 requires >=2 DraftKings games in each year, which implies >=2 total.
    counts = pd.crosstab(g.season, pos, values=dk.eq("draftkings").astype(int),
                         aggfunc="sum").reindex(index=range(2022, 2026), columns=range(1, 22))
    common = counts.fillna(0).ge(2).all()
    require(list(common.index[common]) == list(range(9, 21)), "common support")
    return pos


def masks(g):
    require(g.index.is_unique and g.position.between(1, 21).all()
            and g.model_week.ge(8).all(), "invalid calendar")
    common = g.position.between(9, 20)
    later = g.model_week.gt(8)
    return dict(full=common | ~common, common=common, omit8=later, both=common & later)


def summarize(x):
    require(np.isfinite(x).all() and len(x) == 10022, "draw support")
    lo, hi = np.quantile(x[1:10001], [.025, .975])
    omit = x[-21:]
    neg, pos = int((omit < 0).sum()), int((omit > 0).sum())
    return dict(estimate=x[0], low=lo, high=hi, negative=neg, positive=pos,
                zero_draws=int((x[1:10001] == 0).sum()),
                supported=bool((hi < 0 and neg == 21) or (lo > 0 and pos == 21)))


def analyze(package, repo=Path(".")):
    g, grids, _ = a.cohort(package, repo)
    g["position"] = positions(g, grids, package)
    ref = repo / "docs/research/implementations/2026-12-29-ncaabb-22"
    effects = pd.read_csv(str(ref)+"-effects.csv").set_index(["year", "term"])
    omissions = pd.read_csv(str(ref)+"-omissions.csv", parse_dates=["week"]).set_index(["year", "week"])
    rng = np.random.default_rng(27052025)
    rows, coverage, deletes = [], [], []
    for year in range(2022, 2026):
        grid = grids[year]
        draws = rng.integers(21, size=(10000, 21))
        if year < 2024:
            continue
        h = a.k.m.checked(g[g.season == year])
        filters = masks(h)
        for rule, mask in filters.items():
            q = h[mask]
            t, labels = a.values(q, grid, draws)
            t = t[TERMS]
            coverage.append(dict(year=year, rule=rule, games=len(q), weeks=q.week.nunique(),
                                 first=q.game_date.min(), last=q.game_date.max(), covers=int(q.y.sum()),
                                 week8=int(q.model_week.eq(8).sum()), outside=int((~filters["common"][mask]).sum()),
                                 toward=int(labels.eq("toward").sum()), away=int(labels.eq("away").sum()),
                                 v4=((q.v4-q.y)**2).mean(), broader=((q.broader-q.y)**2).mean()))
            if rule == "full":
                full = t
                a.cv.match(t.tail(21).to_numpy(), omissions.loc[year].loc[grid, TERMS].to_numpy())
                for term in TERMS:
                    s = summarize(t[term].to_numpy())
                    a.cv.match([s[k] for k in ("estimate", "low", "high")],
                               effects.loc[(year, term), ["estimate", "low", "high"]].to_numpy(float))
            else:
                t = pd.concat([t, (t-full).add_prefix("shift_")], axis=1)
            deletes.append(t.tail(21).assign(year=year, rule=rule, week=grid))
            for term in t:
                rows.append(dict(year=year, rule=rule, term=term, **summarize(t[term].to_numpy())))
    return pd.DataFrame(rows), pd.DataFrame(coverage), pd.concat(deletes, ignore_index=True)
