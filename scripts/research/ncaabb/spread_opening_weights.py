"""M3z. Restore original week and price weights to known-date spread records."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_known_dates as m3y
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import WEIGHTS, require, verified

PINS = {
    "effects": "b137e73f00daeffaa0b325a84c1c08b276dba1103338a7426ba0ea325716376d",
    "omissions": "d19ef6dae21d6fc5cd40d3b9d29caab93e3dbe9b649cb73b56525c3d4977cfcd",
    "coverage": "3b36e2ada556e1b8833d730566a4fb8955d1960e7fb60a5e72c09dabd46bceef",
}
TERMS = ["brier", "within_week_price"]


def exclusions(package, x):
    path = "training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv"
    cols = ["game_id", "season", "game_date", "model_week", "model_week_source",
            "model_early_season", "model_srs_snapshot_season", "rating_max_result_date",
            "away_prior_rating_source", "home_prior_rating_source"]
    with ZipFile(package) as z:
        require(sha256(z.read(path)).hexdigest() ==
                "9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179", "master")
        d = pd.read_csv(z.open(path), usecols=cols, dtype={"game_id": str},
                        low_memory=False).set_index("game_id", verify_integrity=True).loc[x.index]
    require(d.season.eq(x.season).all() and d.game_date.eq(x.game_date).all()
            and d.rating_max_result_date.isna().eq(x.missing_max).all(), "source mismatch")
    z = d.loc[x.missing_max].copy()
    require(len(z) == 226 and z.model_week.eq(1).all() and z.model_early_season.eq(True).all()
            and z.model_srs_snapshot_season.eq(z.season-1).all(), "phase")
    z["price"] = np.where(x.loc[z.index, "equal"], "equal", "unequal")
    z["covers"] = x.loc[z.index, "y"].astype(int)
    keys = ["season", "game_date", "price", "model_week", "model_week_source",
            "model_early_season", "model_srs_snapshot_season",
            "away_prior_rating_source", "home_prior_rating_source"]
    return z.groupby(keys, dropna=False).covers.agg(games="size", covers="sum").reset_index()


def cells(g, grid):
    p = g.v4
    data = pd.DataFrame(dict(week=g.week, equal=g.equal, n=1, p=p, y=g.y, py=p*g.y,
                             v4=(p-g.y)**2, midpoint=((p+.5)/2-g.y)**2))
    table = data.groupby(["week", "equal"]).sum().reindex(grid, fill_value=0)
    return table.to_numpy().reshape(22, 2, 6)


def weighted(table, sizes, counts):
    n, p, y, py, v4, midpoint = table.transpose(2, 0, 1)
    require(np.array_equal(n > 0, sizes > 0), "uncovered cell")
    ratio = np.divide(sizes, n, out=np.zeros_like(n), where=n > 0)
    local = -2*(py-np.divide(p*y, n, out=np.zeros_like(n), where=n > 0))
    totals = counts @ sizes
    require((totals > 0).all(), "empty price group")
    result = {}
    for mix, w in [("observed", np.ones_like(totals)/totals.sum(axis=1, keepdims=True)),
                   ("fixed", WEIGHTS/totals)]:
        def aggregate(v):
            return ((counts @ (v*ratio))*w).sum(axis=1)
        match(aggregate(n), 1)
        assoc = aggregate(local)
        result[mix, "v4"] = np.column_stack([aggregate(v4), assoc])
        result[mix, "midpoint"] = np.column_stack([aggregate(midpoint), assoc/2])
    return result


def samples(g, draws):
    grid = pd.MultiIndex.from_product([sorted(g.week.unique()), [True, False]])
    full, kept = cells(g, grid), cells(g[~g.missing_max], grid)
    counts = np.vstack([np.ones(22), [np.bincount(d, minlength=22) for d in draws], 1-np.eye(22)])
    return [weighted(t, mass[:, :, 0], counts) for t, mass in
            [(full, full), (kept, full), (kept, kept)]]


def analyze(package, repo=Path(".")):
    x, base = verified(package)
    prior = m3y.analyze(x, base, repo)
    for (name, digest), frame in zip(PINS.items(), prior, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-26-ncaabb-22-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3y "+name)
    phase = exclusions(package, x)
    require(phase.games.sum() == 226 and phase.covers.sum() == 123, "exclusions")
    rng = np.random.default_rng(27052025)
    samples_by_year = {year: samples(g, rng.integers(22, size=(10000, 22)))
                       for year, g in x.groupby("season")}
    stats, deletions = [], []
    for key in samples_by_year[2022][0]:
        mix, forecast = key
        a, b = [[s[key] for s in samples_by_year[y]] for y in (2022, 2023)]
        full, restored, kept = [np.vstack([v[:10001]-u[:10001], v[0]-u[10001:], v[10001:]-u[0]])
                                for u, v in zip(a, b, strict=True)]
        within, mix_shift = restored-full, kept-restored
        match(within+mix_shift, kept-full)
        sel = "mix == @mix and forecast == @forecast"
        old = prior[0].query(sel).set_index("term").loc[TERMS]
        deleted = prior[1].query(sel)
        match(full[0], old.full_change)
        match(kept[0], old.change)
        match(kept[10001:], deleted[TERMS].to_numpy())
        match((kept-full)[10001:], deleted[["filter_"+t for t in TERMS]].to_numpy())
        match(np.quantile((kept-full)[1:10001], [.025, .975], axis=0).T,
              old[["filter_lo", "filter_hi"]].to_numpy())
        for label, values in [("full", full), ("restored", restored), ("retained", kept),
                              ("restored_minus_full", within), ("retained_minus_restored", mix_shift),
                              ("net", kept-full)]:
            for i, term in enumerate(TERMS):
                v = values[:, i]
                lo, hi = np.quantile(v[1:10001], [.025, .975])
                d = v[10001:]
                stats.append(dict(mix=mix, forecast=forecast, term=term, comparison=label,
                                  estimate=v[0], lo=lo, hi=hi, negative=(d < 0).sum(),
                                  positive=(d > 0).sum(), omit_min=d.min(), omit_max=d.max()))
            out = deleted[["omitted_season", "omitted_week", "mix", "forecast"]].copy()
            out[TERMS] = values[10001:]
            deletions.append(out.assign(comparison=label))
    return pd.DataFrame(stats), pd.concat(deletions, ignore_index=True), phase
