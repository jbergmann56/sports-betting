"""M7b. Paired spread tracking and Brier decomposition on M7a's calendar."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_confidence as opening
from scripts.research.ncaabb import spread_equal_attribution as attribution
from scripts.research.ncaabb.spread_week_blocks import require

ws = attribution.prev.ws
KEYS = ("effects", "omissions", "weekly")
PINS = {"effects": "40828618dc792955ed8bc228288501371c60fb018f008aa5407faefbe83ab489",
        "omissions": "8ced8f11dce9607bb3d28e3017e7ccaf0f1c8f82539d3a3d2a399be9eaef7974"}


def compare(h, grid, draws):
    """All terms use population denominators. Costs are broader minus archived V4."""
    require(h.index.is_unique and grid.is_unique and h.week.isin(grid).all()
            and h.y.isin([0, 1]).all() and h[["v4", "broader"]].gt(0).all().all()
            and h[["v4", "broader"]].lt(1).all().all(), "invalid membership or probability")
    n = len(grid)
    require(draws.shape[1] == n and ((draws >= 0) & (draws < n)).all(), "invalid week draw")
    count = np.zeros((len(draws), n), dtype=int)
    np.add.at(count, (np.arange(len(draws))[:, None], draws), 1)
    weights = np.vstack([np.ones(n), count, 1-np.eye(n)])
    stats, chunks = [], []
    for model in ("v4", "broader"):
        rows = attribution.prev.book.weekly(h.assign(v4=h[model]), grid)
        chunks.append(pd.DataFrame(rows, columns="games x z xx xz loss".split()).assign(
            week=grid, model=model))
        stats.append(ws.split(rows, weights))
    old, new = stats
    parts = attribution.attribute(np.stack(stats))
    a, b = ws.metrics(old), ws.metrics(new)
    r, sd = b[:, 5]-a[:, 5], b[:, 4]-a[:, 4]
    diff = new-old
    # The weekly mean product includes covariance between weeks and overall bias.
    tab = pd.DataFrame(dict(v4_r=a[:, 5], broader_r=b[:, 5], delta_r=r,
                            v4_sd=a[:, 4], broader_sd=b[:, 4], delta_sd=sd,
                            within_alignment=-2*diff[:, 0], between_alignment=-2*diff[:, 1],
                            overall_mean_product=diff[:, 5], weekly_product=diff[:, 5]-2*diff[:, 1],
                            squared_distance=diff[:, 2]+diff[:, 4]+diff[:, 9], **parts))
    ws.match(tab.within_alignment+tab.weekly_product+tab.squared_distance, tab.brier)
    ws.match(tab.within+tab.weekly_means, tab.brier)
    require(np.isfinite(tab.to_numpy()).all(), "incomplete support")
    return tab, pd.concat(chunks, ignore_index=True)


def summarize(g, grids, repo=Path(".")):
    refs = {}
    for key, pin in PINS.items():
        file = repo/f"docs/research/implementations/2026-12-29-ncaabb-22-{key}.csv"
        require(sha256(file.read_bytes()).hexdigest() == pin, "M7a reference")
        refs[key] = pd.read_csv(file)
    rng = np.random.default_rng(27052025)
    rows, leaves, sums = [], [], []
    for year in range(2022, 2026):
        draws = rng.integers(21, size=(10000, 21))
        if year == 2022:
            continue
        grid = grids[year]
        require(grid.equals(pd.date_range(grid.min(), periods=21, freq="W-MON")), "week grid")
        h = attribution.prev.checked(g[g.season == year])
        tab, weekly = compare(h, grid, draws)
        direct, _ = opening.values(h, grid, draws)
        ws.match(tab.brier, direct.brier_change)
        bounds = tab.iloc[1:10001].quantile([.025, .975])
        ref = refs["effects"].query("year == @year and term == 'brier_change'")
        ws.match([tab.brier.iloc[0], *bounds.brier], ref[["estimate", "low", "high"]].values[0])
        omit = tab.tail(21).reset_index(drop=True)
        prev = refs["omissions"].query("year == @year")
        require(pd.DatetimeIndex(prev.week).equals(grid), "omission calendar")
        ws.match(omit.brier, prev.brier_change)
        games = weekly.loc[weekly.model == "v4", "games"].to_numpy().astype(int)
        ws.match(games, prev.games_removed)
        sums.append(weekly.assign(year=year))
        leaves.append(omit.assign(year=year, week=grid, games_removed=games))
        for term in tab:
            lo, hi = bounds[term]
            neg, pos = int((omit[term] < 0).sum()), int((omit[term] > 0).sum())
            supported = (hi < 0 and neg == 21) or (lo > 0 and pos == 21)
            rows.append(dict(year=year, term=term, estimate=tab[term].iloc[0], low=lo, high=hi,
                             negative=neg, positive=pos, active_weeks=int((games > 0).sum()),
                             omit_min=omit[term].min(), omit_max=omit[term].max(),
                             supported=None if term in ("v4_sd", "broader_sd") else supported))
    return pd.DataFrame(rows), pd.concat(leaves, ignore_index=True), pd.concat(sums, ignore_index=True)


def analyze(package, repo=Path(".")):
    g, grids, _ = opening.cohort(package, repo)
    return summarize(g, grids, repo)
