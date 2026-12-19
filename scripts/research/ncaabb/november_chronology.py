"""Retrospective archive inventory. Never join outcomes or select a winning snapshot."""
import hashlib
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from gambling.core.bovada import quotes_from_bovada
from gambling.core.quotes import SIDES


def check(ok, what):
    if not ok:
        raise ValueError(what)


def audit(folder, repo=Path(".")):
    pins = json.loads((repo / "docs/research/implementations/2026-12-19-ncaabb-01-pins.json").read_text())
    batches, records = [], []
    for name, digest in pins.items():
        path = folder / name
        check(hashlib.sha256(path.read_bytes()).hexdigest() == digest, name)
        with zipfile.ZipFile(path) as z:
            def member(filename):
                match, = [p for p in z.namelist() if p.split("/")[-1] == filename]
                return match

            if not any(p.endswith("/V5_predictions.csv") or p == "V5_predictions.csv"
                       for p in z.namelist()):
                continue

            def read(filename, columns):
                return pd.read_csv(z.open(member(filename)), usecols=columns.split(),
                                   dtype={"espn_game_id": str, "bovada_event_id": str})

            d = read("V4_scoring_inputs.csv", "game_id bovada_event_id espn_game_id game_date "
                     "start_time_utc season_week model_week_source quote_captured_utc "
                     "games_count_observed_utc rating_asof_date rating_max_result_date "
                     "away_srs_slope_28d home_srs_slope_28d away_prior_srs home_prior_srs "
                     "away_srs_pregame home_srs_pregame")
            a = read("V4_scored_markets.csv", "game_id market selected_probability")
            b = read("V5_predictions.csv", "game_id market start_time_utc quote_timestamp_utc "
                     "data_cutoff_timestamp_utc scored_timestamp_utc market_line away_or_over_odds "
                     "home_or_under_odds v4_selected_probability primary_shadow_p_positive freeze_name "
                     "authoritative_version")
            has_manifest = any(k.split("/")[-1] == "manifest.json" for k in z.namelist())
            if has_manifest:
                m = json.loads(z.read(member("manifest.json")))
                check(m["captured_utc"] == d.quote_captured_utc.iloc[0] and m["model_sha256"] ==
                      "0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90",
                      "capture or V4 manifest")
            raw = z.read(member("bovada_raw.json"))
            prior = z.read(member("prior_2026_ratings.csv"))
        check(hashlib.sha256(prior).hexdigest() ==
              "e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa", "prior")
        check(d.model_week_source.str.contains("inferred", case=False, na=False).all() and
              d.rating_asof_date.eq("2026-10-31").all() and d.rating_max_result_date.eq("2026-04-07").all(),
              "week or rating dates")
        for side in ["away", "home"]:
            check(d[side+"_srs_slope_28d"].isna().all() and
                  d[side+"_prior_srs"].eq(d[side+"_srs_pregame"]).all(), "carry forward")
        check(d.espn_game_id.notna().all() and d.espn_game_id.is_unique and
              d.quote_captured_utc.nunique() == 1, "IDs")
        v = a.merge(b, on=["game_id", "market"], validate="one_to_one").merge(
            d, on="game_id", validate="many_to_one", suffixes=("", "_input"))
        check(len(v) == len(a) == len(b) == 3*len(d) and v.groupby("game_id").size().eq(3).all()
              and v.freeze_name.eq("NCAABB_V5_PROSPECTIVE_FREEZE_2026").all()
              and v.authoritative_version.eq("V4_PRODUCTION_CANDIDATE").all()
              and np.allclose(v.selected_probability, v.v4_selected_probability, rtol=0, atol=1e-9),
              "model pairing")
        capture = d.quote_captured_utc.iloc[0]
        quotes = {}
        for q in quotes_from_bovada(json.loads(raw), capture, "NCAABB"):
            if q.offered:
                quotes.setdefault((q.event_id, q.market, q.side), []).append(q)
        utc = lambda key: pd.to_datetime(v[key], utc=True)
        tip, quote, score = map(utc, ["start_time_utc", "quote_timestamp_utc", "scored_timestamp_utc"])
        check(utc("start_time_utc_input").eq(tip).all() and quote.eq(utc("quote_captured_utc")).all()
              and score.eq(utc("data_cutoff_timestamp_utc")).all(), "timing fields")
        v["ordered"] = (utc("games_count_observed_utc") <= quote) & (quote < score) & (score < tip)
        v["paired"] = v.primary_shadow_p_positive.notna()
        v["priced"] = v.away_or_over_odds.notna() & v.home_or_under_odds.notna()

        def match(row):
            for j, side in enumerate(SIDES[row.market]):
                line = None if row.market == "Moneyline" else row.market_line
                if row.market == "Spread" and j:
                    line = -line
                odds = row.home_or_under_odds if j else row.away_or_over_odds
                choices = quotes.get((row.bovada_event_id, row.market, side), [])
                if sum(q.line == line and q.american_odds == odds and
                       pd.Timestamp(q.start_utc) == pd.Timestamp(row.start_time_utc)
                       for q in choices) != 1:
                    return False
            return True

        v["both_open"] = [all(quotes.get((row.bovada_event_id, row.market, side))
                              for side in SIDES[row.market]) for row in v.itertuples()]
        v["matched"] = [match(row) for row in v.itertuples()]
        v["linked"] = v.ordered & v.matched & v.paired
        records.append(v)
        batches.append(dict(source=name, date=d.game_date.iloc[0], capture=capture,
                            scored=score.min().isoformat(), week=d.season_week.iloc[0],
                            manifest=has_manifest, games=len(d), markets=len(v), ordered=v.ordered.sum(), paired=v.paired.sum(),
                            priced=v.priced.sum(),
                            not_both_open=(v.priced & ~v.both_open).sum(),
                            open_mismatch=(v.priced & v.both_open & ~v.matched).sum(),
                            matched=v.matched.sum(), linked=v.linked.sum(),
                            raw_sha256=hashlib.sha256(raw).hexdigest()))
    return pd.DataFrame(batches), pd.concat(records, ignore_index=True)
