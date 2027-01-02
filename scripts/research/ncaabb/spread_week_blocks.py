"""P6. Within-season whole-week uncertainty for the fixed P5 spread comparison."""
import hashlib

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_coarser import compare, losses, matched, require

SEED = 27052025
DRAWS = 10000
REFS = ("v4", "prior", "half")


def checked_games(package):
    x, checks = matched(package)
    for table, digest in [
        (checks, "af19b7be1465ca6f6870fca03ff94391043a85352c9d07ef7632db6c7b72ddc8"),
        (compare(x), "3348c6d24cd1e80f872e9e09fad4fd725ae5dff9c303863f3effd8a79ffe779e"),
    ]:
        require(hashlib.sha256(table.to_csv(index=False).encode()).hexdigest() == digest,
                "P5 reconstruction or comparison differs")
    date = pd.to_datetime(x.game_date)
    x["week"] = date - pd.to_timedelta(date.dt.weekday, unit="D")
    require(x.week.dt.weekday.eq(0).all() and x.groupby("week").season.nunique().eq(1).all(),
            "week alignment or season overlap")
    return x


def intervals(g, differences, unit):
    # The final column counts games. Keep each block intact, then weight games equally.
    groups = differences.assign(games=1).groupby([g.season, g[unit]]).sum()
    require(groups.games.sum() == len(g) and groups.index.nlevels == 2, "coverage")
    rng = np.random.default_rng(SEED)
    totals = np.zeros((DRAWS, groups.shape[1]))
    sizes = []
    for year, blocks in groups.groupby(level=0):
        sizes.append(f"{year}={len(blocks)}")
        values = blocks.to_numpy()
        for start in range(0, DRAWS, 100):
            ix = rng.integers(len(values), size=(100, len(values)))
            totals[start:start+100] += values[ix].sum(axis=1)
    ratios = totals[:, :-1] / totals[:, -1:]
    require(np.isfinite(ratios).all(), "invalid bootstrap")
    omitted = (differences.sum()-groups.iloc[:, :-1]).div(len(g)-groups.games, axis=0)
    lo, hi = np.quantile(ratios, [.025, .975], axis=0)
    return len(groups), " ".join(sizes), lo, hi, omitted.min().values, omitted.max().values


def analyze(x):
    rows = []
    for scope, block in [("full", x[x.fallback_level.eq("full_segment")]), ("all", x)]:
        for subset, g in [("original", block), ("known_max", block[~block.missing_max])]:
            require(g.season.nunique() == 4 and g.index.is_unique, "sample coverage")
            scores = {k: losses(g, k) for k in ("broader", *REFS)}
            diff = pd.concat([(scores["broader"]-scores[k]).add_prefix(k+"_")
                              for k in REFS], axis=1)
            for unit in ("week", "game_date"):
                n, sizes, lo, hi, low, high = intervals(g, diff, unit)
                for j, name in enumerate(diff.columns):
                    ref, metric = name.split("_")
                    rows.append(dict(scope=scope, subset=subset, unit=unit, reference=ref,
                                     metric=metric, games=len(g), dates=g.game_date.nunique(),
                                     first=g.game_date.min(), last=g.game_date.max(),
                                     covers=int(g.y.sum()), complete_prices=int(g.complete_price.sum()),
                                     blocks=n, per_season=sizes, broader=scores["broader"][metric].mean(),
                                     baseline=scores[ref][metric].mean(), delta=diff[name].mean(),
                                     lo=lo[j], hi=hi[j], omit_min=low[j], omit_max=high[j]))
    return pd.DataFrame(rows)
