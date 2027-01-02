"""Frozen historical V4 Total HGB vs prior-only regime frequencies."""
import hashlib
import zipfile

import numpy as np
import pandas as pd

from legacy_models.ncaabb_v4 import ncaabb_models as n


def require(condition, message):
    if not condition:
        raise ValueError(message)


def forecasts(package):
    require(hashlib.sha256(package.read_bytes()).hexdigest() ==
            "e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c", "package")
    with zipfile.ZipFile(package) as z:
        def read(name):
            return pd.read_csv(z.open("training_cache/" + name + ".csv"),
                               low_memory=False, dtype={"game_id": str}).set_index("game_id")
        d = read("NCAABB_DB_CLEAN_REBUILT_2021_2025")
        a = read("TOTAL_CORE_OUT_OF_FOLD")
        w = read("NCAABB_WALK_FORWARD_PREDICTIONS")
    w = w[w.market.eq("Total")]
    d = d[n.market_mask(d, "Total")].copy()
    require((len(d), len(a), len(w)) == (24714, 22697, 21592), "coverage")
    require(all(x.index.is_unique for x in (d, a, w)), "duplicate games")
    require((pd.to_datetime(d.total_snapshot_utc, utc=True, format="mixed") <
             pd.to_datetime(d.start_time_utc, utc=True, format="mixed")).all(), "quote timing")
    require(n.boolean(d, "pregame_no_future_results").all() and
            (d.rating_max_result_date.isna() | (d.rating_max_result_date < d.game_date)).all(),
            "rating chronology")
    d["y"], d["pushed"] = n.targets(d, "Total")
    for x, expected in [(a, d[d.game_date >= "2021-02-07"]), (w, d[d.season >= 2022])]:
        cols = ["season", "game_date", "y", "pushed"]
        require(expected[cols].sort_index().equals(x[cols].sort_index()), "alignment")
    a["regime"] = np.where(n.week_early(d.loc[a.index]), "early",
                           np.where(n.boolean(d.loc[a.index], "model_postseason"),
                                    "postseason", "established"))
    a["archived"] = w.p_HistGradientBoosting
    a = a[~a.pushed].copy()
    require(len(a) == 22445 and a.y.isin([0, 1]).all(), "outcomes")
    blocks = []
    for year in range(2022, 2026):
        h = a[a.season < year]
        b = a[a.season == year].copy()
        require(h.game_date.max() < b.game_date.min(), "history overlaps evaluation")
        hist = h.groupby("regime").y
        b["prior_n"] = b.regime.map(hist.size()).fillna(0).astype(int)
        b["specific"] = b.regime.map(hist.mean())
        b["global_rate"] = h.y.mean()
        blocks.append(b)
    x = pd.concat(blocks)
    require(len(x) == 21356 and x.archived.between(0, 1, inclusive="neither").all(), "evaluation")
    for key, target in [("archived", 0.24996462388828472), ("global_rate", 0.24994741425048164)]:
        require(abs(((x[key]-x.y)**2).mean()-target) < 1e-12, "previous Brier")
    return x


def losses(x, key):
    p = x[key]
    require(p.between(0, 1, inclusive="neither").all(), "invalid probability")
    return pd.DataFrame(dict(brier=(p-x.y)**2, logloss=-x.y*np.log(p)-(1-x.y)*np.log1p(-p)))


def sensitivity(g, delta, rng):
    daily = delta.groupby(g.game_date).sum().to_numpy()
    counts = g.groupby("game_date").size().to_numpy()
    draws = []
    for _ in range(100):
        i = rng.integers(0, len(counts), (100, len(counts)))
        draws.append(daily[i].sum(axis=1)/counts[i].sum(axis=1)[:, None])
    lo, hi = np.quantile(np.concatenate(draws), [.025, .975], axis=0)
    result = {}
    for j, metric in enumerate(delta.columns):
        result[metric+"_lo"], result[metric+"_hi"] = lo[j], hi[j]
        for kind, labels in [("date", g.game_date), ("season", g.season)]:
            groups = delta[metric].groupby(labels)
            omitted = (delta[metric].sum()-groups.sum())/(len(g)-groups.size())
            result[metric+"_"+kind+"_min"] = omitted.min()
            result[metric+"_"+kind+"_max"] = omitted.max()
    return result


def compare(package):
    x = forecasts(package)
    rng = np.random.default_rng(27052025)
    rows = []
    for regime, frame in [*x.groupby("regime"), ("all", x)]:
        for season, block in [*frame.groupby("season"), ("pooled", frame)]:
            g = block.dropna(subset=["specific"])
            row = dict(regime=regime, season=season, eligible=len(block), supported=len(g),
                       prior_n=block.prior_n.iloc[0] if regime != "all" and season != "pooled" else None,
                       dates=g.game_date.nunique(), overs=int(g.y.sum()), observed=g.y.mean())
            if len(g):
                for key in ["archived", "specific", "global_rate"]:
                    row[key] = g[key].mean()
                    row.update(losses(g, key).mean().add_prefix(key+"_").to_dict())
                delta = losses(g, "archived")-losses(g, "specific")
                row.update(delta.mean().add_prefix("delta_").to_dict())
                if season == "pooled":
                    row.update(sensitivity(g, delta, rng))
            rows.append(row)
    return pd.DataFrame(rows)
