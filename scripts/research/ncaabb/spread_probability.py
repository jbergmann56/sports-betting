"""December 19 priority 4. Frozen V4 walk-forward away-cover probabilities."""
import hashlib
import zipfile

import numpy as np
import pandas as pd

from legacy_models.ncaabb_v4 import ncaabb_models as n
from scripts.research.ncaabb.hgb_regime import losses, require, sensitivity


def forecasts(package):
    require(hashlib.sha256(package.read_bytes()).hexdigest() ==
            "e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c", "V4 package")
    with zipfile.ZipFile(package) as z:
        def read(name, extra):
            cols = ["game_id", "season", "game_date"] + extra
            df = pd.read_csv(z.open(name+".csv"), dtype={"game_id": str}, low_memory=False,
                             usecols=cols)
            if "market" in extra:
                df = df[df.market.eq("Spread")]
            require(df.game_id.is_unique and df.game_id.notna().all(), name)
            return df.set_index("game_id").sort_index()

        d = read("training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025",
                 ("spread_snapshot_utc start_time_utc spread_time_status away_spread actual_away_margin "
                  "d1_vs_d1 model_week_rule_safe away_srs_pregame home_srs_pregame pregame_no_future_results "
                  "rating_asof_date rating_max_result_date spread_price_complete").split())
        a = read("training_cache/SPREAD_CORE_OUT_OF_FOLD", ["y", "pushed"])
        w = read("NCAABB_V4_WALK_FORWARD_PREDICTIONS",
                 ["market", "y", "pushed", "chosen_model", "p_Matchup_Champion_v4", "p_Segment_Rule"])
        ledger = read("NCAABB_V4_WALK_FORWARD_SCORING",
                      ["market", "selected_model", "fit_before_season", "p_positive", "away_spread"])
    d = d[n.market_mask(d, "Spread")].copy()
    d["y"], d["pushed"] = n.targets(d, "Spread")
    d["lead"] = (pd.to_datetime(d.start_time_utc, utc=True, format="mixed") -
                 pd.to_datetime(d.spread_snapshot_utc, utc=True, format="mixed")).dt.total_seconds()
    require(d.lead.gt(0).all(), "quote chronology")
    require(n.boolean(d, "pregame_no_future_results").all() and
            d.rating_asof_date.eq(d.game_date).all() and
            (d.rating_max_result_date.isna() | pd.to_datetime(d.rating_max_result_date).lt(pd.to_datetime(d.game_date))).all(),
            "rating chronology")
    fields = ["season", "game_date", "y", "pushed"]
    require(a[fields].equals(d.loc[d.game_date.ge("2021-02-07"), fields]), "OOF identity")
    require(w[fields].equals(a.loc[a.season.ge(2022), fields]), "walk-forward identity")
    require(ledger[["season", "game_date", "away_spread"]].equals(
        d.loc[d.season.ge(2022), ["season", "game_date", "away_spread"]]), "scoring identity")
    require(ledger.fit_before_season.eq(w.season).all() and ledger.selected_model.eq(w.chosen_model).all()
            and w.chosen_model.eq("Segment_Rule").all(), "route or fold")
    require(all(np.allclose(w.p_Matchup_Champion_v4, p, atol=1e-12, rtol=0)
                for p in (w.p_Segment_Rule, ledger.p_positive)), "archived probability")
    a["v4"] = w.p_Matchup_Champion_v4
    a["lead"] = d.lead
    a["missing_max"] = d.rating_max_result_date.isna()
    a["complete_price"] = d.spread_price_complete
    a["half"] = 0.5
    valid = a[~a.pushed].copy()
    require(valid.y.isin([0, 1]).all(), "away cover")
    blocks = []
    for season in range(2022, 2026):
        h = valid[valid.season < season]
        g = valid[valid.season == season].copy()
        require(len(h) and h.game_date.max() < g.game_date.min(), "prior chronology")
        g["prior_n"] = len(h)
        g["prior"] = h.y.mean()
        blocks.append(g)
    return pd.concat(blocks), a, d


def compare(x):
    rows = []
    # Two descriptive restrictions hold original predictions and prior rates fixed.
    groups = [("all", x), *x.groupby("season"), ("known_max", x[~x.missing_max]),
              ("without_2023", x[x.season.ne(2023)])]
    for label, g in groups:
        row = dict(sample=label, games=len(g), dates=g.game_date.nunique(), first=g.game_date.min(),
                   last=g.game_date.max(), covers=int(g.y.sum()), actual=g.y.mean(),
                   prior_n=None if g.season.nunique() > 1 else int(g.prior_n.iloc[0]),
                   missing_max=int(g.missing_max.sum()), complete_price=int(g.complete_price.sum()),
                   v4_sd=g.v4.std(ddof=0), v4_bias=g.v4.mean()-g.y.mean())
        for key in ("v4", "prior", "half"):
            row[key+"_mean"] = g[key].mean()
            row.update(losses(g, key).mean().add_prefix(key+"_").to_dict())
        for ref in ("prior", "half"):
            delta = losses(g, "v4")-losses(g, ref)
            prefix = "vs_"+ref+"_"
            row.update(delta.mean().add_prefix(prefix).to_dict())
            if g.season.nunique() > 1:
                row.update({prefix+k: v for k, v in
                            sensitivity(g, delta, np.random.default_rng(27052025)).items()})
            else:
                rest = x[x.season.ne(label)]
                diff = losses(rest, "v4")-losses(rest, ref)
                row.update(diff.mean().add_prefix(prefix+"omit_").to_dict())
        rows.append(row)
    return pd.DataFrame(rows)
