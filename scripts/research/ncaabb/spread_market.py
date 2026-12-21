"""December 20 M1–M2. Archived paired spread prices, no live quote claims."""
import hashlib
import zipfile

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_week_blocks import checked_games, intervals, losses, require


def implied(odds):
    valid = np.isfinite(odds) & odds.abs().ge(100)
    a = odds.where(valid)
    return a.abs().where(a.lt(0), 100)/(100+a.abs())


def paired(package):
    x = checked_games(package)
    x = x[x.complete_price.eq(True)].copy()
    require(len(x) == 10233 and set(x.season) == {2022, 2023}, "priced cohort")
    with zipfile.ZipFile(package) as z:
        def read(name, cols):
            frame = pd.read_csv(z.open(name+".csv"), dtype={"game_id": str},
                                low_memory=False, usecols=["game_id"]+cols.split())
            if "market" in frame:
                frame = frame[frame.market.eq("Spread")]
            require(frame.game_id.is_unique and frame.game_id.notna().all(), name)
            return frame.set_index("game_id").reindex(x.index)

        d = read("training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025",
                 "season game_date away_id home_id away_team home_team spread_source spread_bookmaker "
                 "spread_snapshot_utc start_time_utc spread_time_status away_spread home_spread "
                 "spread_away_odds spread_home_odds away_score home_score away_spread_result home_spread_result")
        s = read("NCAABB_V4_WALK_FORWARD_SCORING",
                 "market season game_date away_team home_team away_spread selected_side quoted_odds "
                 "selected_market_no_vig_p")
        w = read("NCAABB_V4_WALK_FORWARD_PREDICTIONS", "market p_Market_Benchmark")
    require(w.p_Market_Benchmark.eq(.5).all(), "frozen spread constant control")
    away = s.selected_side.eq("Away")
    a, h = d.spread_away_odds, d.spread_home_odds
    pa, ph = implied(a), implied(h)
    x["market"] = pa/(pa+ph)
    x["vig"] = pa+ph-1
    x["error"] = (x.market-s.selected_market_no_vig_p.where(away, 1-s.selected_market_no_vig_p)).abs()
    x["book"] = d.spread_bookmaker
    x["equal"] = a.eq(h)
    utc = lambda col: pd.to_datetime(col, utc=True, format="mixed", errors="coerce")
    lead = (utc(d.start_time_utc)-utc(d.spread_snapshot_utc)).dt.total_seconds()
    margin = d.away_score-d.home_score+d.away_spread
    tests = {
        "identity": (d.season.eq(x.season) & d.game_date.eq(x.game_date) &
                     s.season.eq(x.season) & s.game_date.eq(x.game_date) &
                     d.away_id.notna() & d.home_id.notna() & d.away_id.ne(d.home_id) &
                     d.away_team.eq(s.away_team) & d.home_team.eq(s.home_team)),
        "line": (np.isfinite(d.away_spread) & d.away_spread.eq(-d.home_spread) &
                 d.away_spread.eq(s.away_spread)),
        "source": (d.spread_source.eq("Historical odds archive") &
                   d.spread_bookmaker.str.strip().str.len().gt(0) &
                   d.spread_bookmaker.ne("Source book unspecified")),
        "time": (lead.gt(0) & lead.eq(x.lead) & d.spread_time_status.eq("Verified before scheduled tip")),
        "prices": (pa.notna() & ph.notna() & s.selected_side.isin(["Away", "Home"]) &
                   s.quoted_odds.eq(a.where(away, h))),
        "no_vig": x.error.le(1e-9),
        "result": (np.isfinite(margin) & margin.ne(0) & margin.gt(0).eq(x.y.eq(1)) &
                   d.away_spread_result.eq(np.where(x.y.eq(1), "Win", "Loss")) &
                   d.home_spread_result.eq(np.where(x.y.eq(1), "Loss", "Win"))),
    }
    x["status"] = np.select([~ok.fillna(False).to_numpy(dtype=bool) for ok in tests.values()],
                            list(tests), default="included")
    audit = x.groupby(["season", "status"], as_index=False).size()
    return x[x.status.eq("included")].copy(), audit


def compare(x):
    require(set(x.season) == {2022, 2023}, "both priced seasons required")
    rows = []
    for label, g in [("pooled", x), *x.groupby("season")]:
        market = losses(g, "market")
        for key in ["market", "v4", "broader", "half"]:
            score = losses(g, key)
            delta = score-market
            n, sizes, lo, hi, low, high = intervals(g, delta, "week")
            row = dict(sample=label, forecast=key, games=len(g), first=g.game_date.min(),
                       last=g.game_date.max(), dates=g.game_date.nunique(), weeks=n, books=g.book.nunique(),
                       away_covers=int(g.y.sum()), observed=g.y.mean(), mean=g[key].mean(),
                       bias=g[key].mean()-g.y.mean(), sd=g[key].std(ddof=0),
                       equal_prices=int(g.equal.sum()), mean_overround=g.vig.mean(),
                       min_lead=g.lead.min(), median_lead=g.lead.median(), max_lead=g.lead.max(),
                       missing_max=int(g.missing_max.sum()), max_no_vig_error=g.error.max(),
                       changed=int((g.v4-g.broader).abs().gt(1e-12).sum()),
                       id_sha256=hashlib.sha256("\n".join(sorted(g.index)).encode()).hexdigest())
            for j, metric in enumerate(delta.columns):
                row[metric] = score[metric].mean()
                for suffix, value in zip(["delta", "lo", "hi", "omit_min", "omit_max"],
                                         [delta[metric].mean(), lo[j], hi[j], low[j], high[j]]):
                    row[metric+"_"+suffix] = value
            rows.append(row)
    return pd.DataFrame(rows)
