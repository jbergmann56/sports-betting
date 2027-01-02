"""Evaluate fixed historical anchor forecasts on the selected Bovada captures.

Pass checksum-pinned, local research evidence only. The archived raw response
verification stays with its original source audit. This module rechecks the
pinned receipt metadata, identity, official scores, clocks and linked weeks.
"""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from math import fsum
from pathlib import Path
from zipfile import ZipFile

from nhl_plan_a_individual_historical_calibration_20261229 import (
    COUNTS, DIGESTS, PREDICTIONS, calibration_metrics, check, csv_rows,
    logloss, market_probabilities, original_finals, unique_index, verified, week_test,
)
from nhl_plan_a_individual_anchor_season_20261229 import PRIOR, UPDATE, analyze as seasonal

PIN = {
    "selected_pairs":"561e1b89347d14159738bab08c795a66486f8a13d29f769b939c6d00470cb2f8",
    "forecast_ledger":"d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d",
    "clock":"1bf487a5f28667941b57c42d213ccc1642e2ae3c983f1fb219c4a60d7646eedf",
    "groups":"0857ac786cd811ff28b19088aa2885134c9ae1bca716f873015db8b41863cf51",
    "receipts":"950094f7bea951f62347f3d0ac6e14dfb4d32624f488cb65bd3a1aa6285ad550",
    "daily_fits":"8f23937fc6b3db114696392c988da085e6401b16eabe3443e89186efc0cc243e",
}


def week(day):
    d = date.fromisoformat(day)
    return (d-timedelta(days=d.weekday())).isoformat()


def linked_weeks(all_pairs, receipts, supplied):
    parents = {}
    def root(v):
        while parents[v] != v:
            v = parents[v]
        return v

    by_receipt = defaultdict(list)
    for r in all_pairs:
        w = week(r["date"])
        parents.setdefault(w,w)
        by_receipt[r["response_sha256"]].append(r)
    check(len(by_receipt) == 39 and set(by_receipt) == set(receipts),"Original receipt coverage changed")
    bins = defaultdict(set)
    for dig, group in by_receipt.items():
        source = receipts[dig]
        keys = ("capture_utc","original_url","replay_url","request_utc","retrieved_utc")
        check(all(a[k] == source[k] for a in group for k in keys), "Receipt field differs")
        check(all(a["season"] == source["season"] for a in group),"Receipt season differs")
        check(datetime.fromisoformat(source["request_utc"]) <= datetime.fromisoformat(source["retrieved_utc"]),
              "Receipt times reversed")
        weeks = {week(a["date"]) for a in group}
        check(weeks == set(source["weeks"].split("|")),"Receipt week membership differs")
        check(len(group) == int(source["pairs"]) and
              len({a["game_id"] for a in group}) == int(source["games"]),"Receipt denominator differs")
        bins[source["capture_utc"][:8]].update(weeks)
    for weeks in bins.values():
        pivot = min(root(w) for w in weeks)
        for w in weeks:
            parents[root(w)] = pivot
    result = {w:root(w) for w in parents}
    check(result == supplied,"Linked calendar weeks differ from fixed protocol")
    check(all(result[w] == r["block"] for r in receipts.values() for w in r["weeks"].split("|")),
          "Receipt block differs")
    return result


def analyze(paths):
    p = {n:Path(path) for n,path in paths.items()}
    evidence = {n:csv_rows(verified(p[n].read_bytes(), digest)) for n,digest in PIN.items()}
    season = seasonal({n:p[n] for n in ("predictions_zip","official_zip","official_receipts","games_csv")})
    forecasts = {(r["game_id"],r["date"], k.split("|")[1]):r for k,d in season["forecasts"].items()
                 for r in d["rows"]}
    forecast_dates = {(r,k.split("|")[1]):v for k,d in season["forecasts"].items()
                      for r,v in d["dates"].items()}
    check(len(forecasts) == 8394 and len(forecast_dates) == 1368,"Locked seasonal populations differ")
    k_id = lambda r:(r["game_id"],r["date"],r["market"])
    external = unique_index(evidence["forecast_ledger"],k_id)
    check(set(external) == set(forecasts),"Published seasonal predictions do not match")
    max_pred_error = 0.0
    for k,r in forecasts.items():
        q = external[k]
        check(r["y"] == int(q["observed"]) and r["week"] == q["week"],"Published target differs")
        max_pred_error = max(max_pred_error,*(abs(float(q[n])-r[b]) for n,b in (
            ("anchor","original"),("prior",PRIOR),("update",UPDATE))))
    check(max_pred_error < 1e-10,"Published seasonal forecast did not reproduce")
    all_pairs = csv_rows(verified(p["all_pairs"].read_bytes(),DIGESTS["market_csv"]))
    published_blocks = {w:r["block"] for r in evidence["groups"] for w in r["weeks"].split("|")}
    receipts = unique_index(evidence["receipts"],lambda r:r["response_sha256"])
    block_by_week = linked_weeks(all_pairs,receipts,published_blocks)
    elig = unique_index([r for r in all_pairs if r["edition"] == "selected" and
                 (r["season"],r["market"]) in COUNTS and r["structural_candidate"] == "1"],k_id)
    matched = unique_index(evidence["selected_pairs"],k_id)
    clocks = unique_index(evidence["clock"],k_id)
    input_dates = unique_index(evidence["daily_fits"],lambda r:(r["date"],r["market"]))
    check(set(elig) == set(matched) == set(clocks),"Fixed eligible cases or clocks differ")
    check(Counter((r["season"],r["market"]) for r in elig.values()) == COUNTS,
          "Selected sample size differs")
    with ZipFile(p["predictions_zip"]) as z:
        source_rows = csv_rows(verified(z.read(PREDICTIONS),DIGESTS["predictions_csv"]))
    all_ids = {r["game_id"] for r in source_rows if r["track"] == "ML_outcome"}
    finals = original_finals(p["official_zip"],p["official_receipts"].read_bytes(),all_ids)
    official_by_year = defaultdict(list)
    for gid,g in finals.items():
        official_by_year[int(gid[:4])+1].append((g[0],datetime.fromisoformat(g[1]),gid))
    original_key = unique_index([r for r in source_rows if r["track"].endswith("_outcome")],
                                lambda r:(r["game_id"],r["date"],r["track"].split("_")[0]))
    rows = []
    for k,q in sorted(elig.items()):
        source = matched[k]
        clock = clocks[k]
        f = forecasts[k]
        b = input_dates[(q["date"],q["market"])]
        live = forecast_dates[(q["date"],q["market"])]
        orig = original_key[k]
        year = int(source["year"])
        gid = q["game_id"]
        league_date,start,away,home,ag,hg,phase,period = finals[gid]
        keys = ("capture_utc","response_sha256","original_url","replay_url","request_utc",
                "retrieved_utc","event_id","market_id","outcome_id","other_outcome_id",
                "price_id","other_price_id","side","other","handicap","other_handicap",
                "american","other_american","cutoff_utc","start_utc","away","home")
        check(all(q[key] == source[key] for key in keys),"Selected price or receipt differs")
        check(all(clock[key] == q[key] for key in ("capture_utc","response_sha256")),
              "Calibration quote identity differs")
        check((q["date"],q["start_utc"],q["away"],q["home"]) == (league_date,start,away,home),
              "Selected market official identity differs")
        check(q["forecast_issuance"] == clock["issuance"] == "UNVERIFIED","Forecast issuance status differs")
        check(q["contract_match"] == q["team_clock"] == "1" and
              (q["market"] == "OU" or not q["pending_league"]),"Original clock gate differs")
        check(q["forecast_line"] == orig["line"] == {"ML":"","PL":"-1.5","OU":"6.5"}[q["market"]],
              "Original contract line differs")
        check((q["side"],q["other"]) == (("O","U") if q["market"] == "OU" else ("H","A")),
              "Original quote side differs")
        clock_time = datetime.strptime(q["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        check(clock_time < datetime.fromisoformat(q["cutoff_utc"]) <= datetime.fromisoformat(start)
              and clock_time.timestamp()*1000 < int(q["book_start_ms"]),"Quote deadline differs")
        cutoff = (date.fromisoformat(league_date)-timedelta(days=7)).isoformat()
        prior = official_by_year[year-1]
        allowed = [g for g in official_by_year[year] if g[0] <= cutoff]
        current_date = max((g[0] for g in allowed),default=None)
        check(b["cutoff_inclusive"] == cutoff and int(b["prior_games"]) == len(prior)
              and int(b["current_games"]) == len(allowed) == live["current_games"]
              and live["latest_eligible_current_date"] == current_date,
              "Recalibration fit uses different historical observations")
        latest_time = max(t for d,t,g in prior+allowed)
        permitted_ids = {g for d,t,g in prior+allowed if t == latest_time}
        gap = int((clock_time-latest_time).total_seconds())
        block = block_by_week[week(league_date)]
        check(clock["through"] == b["through"] == max(d for d,t,g in prior+allowed)
              and clock["block"] == block and clock["schedule_screen"] == "CLEAR_24H"
              and gap == int(clock["gap_seconds"]) and gap > 86400
              and clock["last_input_game"] in permitted_ids,"Calibration availability differs")
        y = int({"ML":hg>ag,"PL":hg-ag>=2,"OU":hg+ag>=7}[q["market"]])
        check(y == f["y"] == int(source["observed"]) and float(orig["push_probability"]) == 0,
              "Original market settlement differs")
        fair = market_probabilities(q,q["side"])
        check(abs(fair-float(source["market_fair"])) < 1e-12,"No-vig probability differs")
        rows.append({**f,"season":q["season"],"market":q["market"],"block":block,
                     "market_baseline":fair,"capture_gap_seconds":gap})
    return compare(rows), {"contracts":len(rows),"unique_games":len({r["game_id"] for r in rows}),
            "verified_receipt_records":len(receipts),"unverified_forecast_issuances":len(rows),
            "min_fit_lead_seconds":min(r["capture_gap_seconds"] for r in rows),
            "published_forecast_max_difference":max_pred_error}


def compare(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["season"],row["market"])].append(row)
    results = {}
    for (season,market), group in sorted(grouped.items()):
        n = len(group)
        y = [r["y"] for r in group]
        obs = fsum(y)/n
        p_market = [r["market_baseline"] for r in group]
        keys = ("original",PRIOR,UPDATE,"market_baseline")
        models = {}
        bands = {}
        inference = {}
        for key in keys:
            p = [r[key] for r in group]
            model = calibration_metrics(p,y)
            model["forecast_minus_observed"] = model["mean"]-obs
            models[key] = model
            if key == "market_baseline":
                continue
            band_rows = {}
            for tag,lo,hi in (("below_40",0,.4),("40_to_below_60",.4,.6),("60_and_up",.6,1)):
                ix = [i for i,q in enumerate(p_market) if lo <= q < hi]
                band_rows[tag] = {"games":len(ix)}
                if ix:
                    band_rows[tag].update(predicted_minus_market=fsum(p[i]-p_market[i] for i in ix)/len(ix),
                        observed_minus_market=fsum(y[i]-p_market[i] for i in ix)/len(ix))
            bands[key] = band_rows
            dl = [logloss(a,c)-logloss(b,c) for a,b,c in zip(p,p_market,y)]
            test = {"delta":fsum(dl)/n}
            if season == "2024-25":
                blocks = [{**r,"week":r["block"]} for r in group]
                out = week_test(blocks,dl)
                separate = week_test(group,dl)
                check(out["weeks"] == {"ML":8,"PL":8,"OU":6}[market],"Unexpected linked group count")
                test.update(linked=out,monday_weeks_sensitivity={
                    "weeks":separate["weeks"],"interval":separate["interval"],
                    "omit_range":separate["loo_range"]})
            inference[key] = test
        results[f"{season}|{market}"] = {"games":n,"observed":obs,"models":models,
                      "market_bands":bands,"contrasts":inference}
    rank = sorted((v["linked"]["p"] if v["linked"]["p"] is not None else 1.0,k,name)
        for k,r in results.items() for name,v in r["contrasts"].items() if "linked" in v)
    check(len(rank) == 9,"Wrong contrast count")
    running = 0.0
    for i,(p,k,name) in enumerate(rank):
        running = max(running,min(1.,(len(rank)-i)*p))
        results[k]["contrasts"][name]["linked"]["holm_p"] = running
    return results

