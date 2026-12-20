"""P5. Matched V4 Spread test. Set PYTHONPATH=legacy_models/ncaabb_v4."""
import zipfile

import numpy as np
import pandas as pd
import ncaabb_matchup as nm

from scripts.research.ncaabb.spread_fallback import LEVELS, records
from scripts.research.ncaabb.hgb_regime import losses, require, sensitivity


def inputs(package):
    with zipfile.ZipFile(package) as z:
        def read(name, cols=None):
            return pd.read_csv(z.open(name+".csv"), low_memory=False, dtype={"game_id": str},
                               usecols=cols)

        d = read("training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025")
        raw = read("training_cache/SPREAD_CORE_OUT_OF_FOLD")
        ledger = read("NCAABB_V4_WALK_FORWARD_SCORING", LEVELS[1:] + (
            "game_id market selected_side selected_probability p_positive learned_home_court_points "
            "structure_cover_edge fallback_level evidence_segment raw_n effective_n latest_evidence_season"
        ).split())
    safe = d[nm.boolean(d, "d1_vs_d1") & nm.boolean(d, "model_week_rule_safe")]
    cut = pd.to_datetime(safe.rating_max_result_date)
    require(nm.boolean(safe, "pregame_no_future_results").all() and
            (cut.isna() | cut.lt(pd.to_datetime(safe.game_date))).all(), "court history")
    q = raw.merge(d.drop(columns=["season", "game_date"]), on="game_id", validate="one_to_one")
    require(len(q) == len(raw) == 22697, "history coverage")
    blocks = []
    for year, g in q.groupby("season"):
        train = safe[safe.season < year] if year > 2021 else safe[
            safe.season.eq(2021) & safe.game_date.lt("2021-02-07")]
        require(train.game_date.max() < g.game_date.min(), "court cutoff")
        blocks.append(nm.prepare(g, "Spread", nm.estimate_hfa(train)))
    return pd.concat(blocks, ignore_index=True), ledger[ledger.market.eq("Spread")].set_index("game_id")


def verify(test, params, ledger):
    base = ledger.loc[test.game_id].reset_index(drop=True)
    p, ev = nm.apply_regimes(params, test, "Spread")
    b1, b0 = [nm.odds_profit(nm.num(test, c).to_numpy()) for c in nm.odds_columns("Spread")]
    away = np.where(np.isfinite(b1) & np.isfinite(b0), b1*p-(1-p) >= b0*(1-p)-p, p >= .5)
    checks = {k: test[k] for k in LEVELS[1:]}
    checks.update({k: ev[k] for k in ("fallback_level", "evidence_segment", "latest_evidence_season")})
    checks.update(raw_n=ev.n, selected_side=np.where(away, "Away", "Home"))
    for k, values in checks.items():
        require(base[k].eq(values).all(), f"{k} mismatches {base[k].ne(values).sum()}")
    require(test.structural_side1.eq(base.structure_cover_edge.ge(0)).all(), "structural orientation")
    errors = {}
    for k, values in dict(learned_home_court_points=test.learned_home_court_points,
                          structure_cover_edge=test.structure_cover_edge, effective_n=ev.n_eff,
                          p_positive=p, selected_probability=np.where(away, p, 1-p)).items():
        error = np.abs(base[k].to_numpy()-np.asarray(values)).max()
        require(error <= 1e-9, f"{k} max error {error}")
        errors["max_error_"+k] = error
    return dict(season=int(test.season.iloc[0]), forecasts=len(test),
                court=test.learned_home_court_points.iloc[0], **errors)


def matched(package):
    x = records(package)
    q, ledger = inputs(package)
    folds, checks = [], []
    for year in range(2022, 2026):
        hist = q[q.season < year]
        test = q[q.season == year].reset_index(drop=True)
        require(hist.game_date.max() < test.game_date.min(), "history cutoff")
        params = nm.fit_regimes(hist, "Spread")
        checks.append(verify(test, params, ledger))
        folds.append((test, params))
    require(sum(r["forecasts"] for r in checks) == len(ledger) == 21593, "parity coverage")

    # Require every fold to pass before dropping the full level in memory.
    blocks = []
    for test, params in folds:
        coarse = {**params, "cells": {**params["cells"], "full_segment": {}}}
        p, ev = nm.apply_regimes(coarse, test, "Spread")
        require(ev.latest_evidence_season.lt(test.season).all() and
                ev.fallback_level.isin(LEVELS[:-1]).all(), "broader evidence")
        blocks.append(pd.DataFrame(dict(game_id=test.game_id, broader=p, level=ev.fallback_level,
                                        support=ev.n_eff)).set_index("game_id"))
    x = x.join(pd.concat(blocks), validate="one_to_one")
    other = x[~x.fallback_level.eq("full_segment")]
    require(len(other) == 6720 and other.level.eq(other.fallback_level).all() and
            np.allclose(other.broader, other.v4, atol=1e-12, rtol=0), "unaffected games")
    return x, pd.DataFrame(checks)


def compare(x):
    rows = []
    for scope, block in [("full", x[x.fallback_level.eq("full_segment")]), ("all", x)]:
        delta = losses(block, "broader")-losses(block, "v4")
        for season, g in [("pooled", block), *block.groupby("season")]:
            row = dict(scope=scope, season=season, games=len(g), dates=g.game_date.nunique(),
                       covers=int(g.y.sum()), first=g.game_date.min(), last=g.game_date.max(),
                       changed=int((g.broader-g.v4).abs().gt(1e-12).sum()),
                       original_support=g.effective_n.median(), broader_support=g.support.median(),
                       mean_abs_shift=(g.broader-g.v4).abs().mean())
            row.update({k: int(g.level.eq(k).sum()) for k in LEVELS[:-1]})
            for key in ("v4", "broader", "prior", "half"):
                row[key+"_mean"] = g[key].mean()
                row.update(losses(g, key).mean().add_prefix(key+"_").to_dict())
            row.update(delta.loc[g.index].mean().add_prefix("delta_").to_dict())
            if season == "pooled":
                row.update(sensitivity(g, delta, np.random.default_rng(27052025)))
            else:
                row.update(delta.drop(g.index).mean().add_prefix("omit_").to_dict())
            rows.append(row)
    return pd.DataFrame(rows)
