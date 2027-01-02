"""A7/A12. Trace two saved manual boards and source timing without grading."""
import hashlib
import json
from pathlib import Path
import re
import zipfile

import numpy as np
import pandas as pd

from scripts.research.ncaabb.november_chronology import audit, check


def trace(folder, repo=Path(".")):
    batches, markets = audit(folder, repo)
    transfer = folder / "NCAABB_20261128_MODELDATA_TRANSFER.zip"
    handoff = folder / "NCAABB_20261128_FINAL_HANDOFF.zip"
    check(hashlib.sha256(transfer.read_bytes()).hexdigest() ==
          "1368ae6941688290a511c0162ee13d51e980f4dbf94a637a477a0bbce1ac5a19", "transfer")
    check(hashlib.sha256(handoff.read_bytes()).hexdigest() ==
          "2759964410cbc9ae10556b03e949bd3890a52a22dbd9369dd1fba1fc472a6931", "handoff")
    with zipfile.ZipFile(handoff) as h:
        check(h.read("original/"+transfer.name) == transfer.read_bytes(), "nested copy")
    with zipfile.ZipFile(transfer) as t:
        other = [s.split("|") for s in t.read("run28/quotes.txt").decode().splitlines()]
        check(json.loads(t.read("run28/manifest28.json"))["quote_timing"] == "Unverified", "timing")
        source26 = "NCAABB_CAPTURE_20261126_USER_PRICES.zip"
        check(t.read("recovered/"+source26) == (folder/source26).read_bytes(), "Nov 26 copy")
        raw26, = [k for k in t.namelist() if k.endswith("/bovada_raw.json")]
        check(hashlib.sha256(t.read(raw26)).hexdigest() ==
              batches.loc[batches.source.eq(source26), "raw_sha256"].item(), "raw copy")
    timing, prices = [], []
    for b in batches.itertuples():
        with zipfile.ZipFile(folder / b.source) as z:
            def read(name):
                k, = [k for k in z.namelist() if k.split("/")[-1] == name]
                return z.read(k)

            m = json.loads(read("scoreboard_fetch_manifest.json"))
            c = json.loads(read("counts_audit.json"))
            last = max(pd.Timestamp(j["retrieved_utc"]) for j in m)
            cap = pd.Timestamp(b.capture)
            g = markets[markets.quote_captured_utc == b.capture]
            check(last == pd.Timestamp(c["counts_observed_latest_utc"]) < cap and
                  pd.Timestamp(c["quote_cutoff_utc"]) == cap and
                  pd.to_datetime(g.games_count_observed_utc, utc=True).eq(last).all(), "count chain")
            manual = "USER_PRICES" in b.source
            script = read("normalize.py" if manual else "prepare_and_score.py").decode()
            write = script.index("to_csv(")
            if manual:
                check(script.index("stamp=dt.datetime.now") < write, "processing time")
            else:
                check(script.index("V4_scoring_inputs.csv") < script.index("score_ncaabb_v4.py"),
                      "source ordering")
            logs = [k for k in z.namelist() if k.endswith("log.txt")]
            markers = sum(bool(re.search(rb"feature_(build|built|asof)|built_at|feature_cutoff",
                                         z.read(k), re.I)) for k in logs)
            timing.append(dict(date=b.date, capture=b.capture, files=len(m), last_fetch=last.isoformat(),
                               gap_seconds=(cap-last).total_seconds(), logs=len(logs),
                               explicit_markers=markers, manual=manual))
            if not manual:
                continue
            meta = json.loads(read("quote_capture.json"))
            check(meta["original_book_timestamp"] == "UNKNOWN" and meta["captured_utc"] == b.capture,
                  "manual timestamp")
            check(not any("bovada_alternate" in k for k in z.namelist()), "alternate present")
            is28 = b.date.endswith("28")
            if is28:
                fetch, = [j for j in json.loads(read("source_fetch_manifest.json"))
                          if j["file"] == "bovada_raw.json"]
                check(fetch["bytes"] == len(read("bovada_raw.json")), "response size")
                lag = (cap-pd.Timestamp(fetch["retrieved_utc"])).total_seconds()
            else:
                lag = None
            raw = read("user_prices.txt" if is28 else "user_supplied_prices.txt")
            packet = [line.split("|")[-10:] for line in raw.decode().splitlines()]
            cols = "away_team home_team away_spread spread_away_odds spread_home_odds away_moneyline home_moneyline total_line over_odds under_odds".split()
            d = pd.read_csv(z.open(next(k for k in z.namelist() if k.endswith("/V4_scoring_inputs.csv"))),
                            usecols=["game_id"]+cols)
            check(len(packet) == len(d) == b.games, "manual coverage")
            manual_pairs = {}
            for values, row in zip(packet, d.itertuples()):
                check(values[:2] == [row.away_team, row.home_team], "team order")
                numbers = [float(x) if x else np.nan for x in values[2:]]
                check(np.allclose(numbers, [getattr(row, k) for k in cols[2:]], rtol=0, atol=0,
                                  equal_nan=True), "manual input")
                spread, ao, ho, am, hm, total, over, under = numbers
                for market, pair in {"spread": (spread, ao, ho), "total": (total, over, under),
                                     "moneyline": (np.nan, am, hm)}.items():
                    manual_pairs[row.game_id, market] = pair
            if is28:
                check(len(other) == len(packet), "transfer length")
                diff = [[j for j in range(10) if a[j] != b2[j]] for a, b2 in zip(other, packet)]
                check(sorted(x for x in diff if x) == [[0, 1], [2, 3, 4, 5, 6]], "transfer conflicts")
                game = d.iloc[diff.index([2, 3, 4, 5, 6])].game_id
                conflicts = g[g.game_id.eq(game) & g.both_open & ~g.matched]
                check(set(conflicts.market) == {"Spread", "Moneyline"}, "conflict markets")
            verification = {(j["game_id"], j["market"]): j for j in json.loads(read("price_verification.json"))}
            check(len(verification) == len(g) == len(manual_pairs), "pair count")
            for row in g.itertuples():
                key = row.game_id, row.market.lower()
                check(np.allclose(manual_pairs[key], [row.market_line, row.away_or_over_odds,
                                                       row.home_or_under_odds], rtol=0, atol=0,
                                  equal_nan=True), "V5 copy")
                if not row.priced:
                    continue
                check(verification[key]["exact_current_bovada"] == row.matched or not row.both_open,
                      "price correspondence")
            for market, block in g.groupby("market"):
                prices.append(dict(date=b.date, market=market, rows=len(block), priced=block.priced.sum(),
                                   exact_open=block.matched.sum(), closed_or_partial=(block.priced &
                                   ~block.both_open).sum(), open_difference=(block.priced &
                                   block.both_open & ~block.matched).sum(), fetch_to_processing_s=lag))
    return pd.DataFrame(timing), pd.DataFrame(prices)
