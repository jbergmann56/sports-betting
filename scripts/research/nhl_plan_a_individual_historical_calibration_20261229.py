"""Evaluate two historical NHL structural cohorts using pinned original evidence.

The caller supplies audit data files and receives a research result in memory.
The archive contains original forecasts. Only the six frozen market cohorts are scored.
"""
from collections import Counter, defaultdict
from csv import DictReader
from datetime import date, timedelta, datetime, timezone
from hashlib import sha256
from io import StringIO
import json
from math import fsum, log, sqrt
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.optimize import brentq, root
from scipy.special import expit, logit
from scipy.stats import t

PREDICTIONS = "outputs/nhl_segments_2025/NHL_WALK_FORWARD_SEGMENT_PREDICTIONS_2023_2025.csv"
DIGESTS = {
    "predictions_zip": "cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96",
    "predictions_csv": "d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902",
    "market_csv": "c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb",
    "boards_csv": "ebc490c9f1ace248e5dedb006e215edcba49a9b60f42f3ac75e02cce79e77ad6",
    "clock_csv": "803f892688d0cdd565b801a2142e46ef62d2e8ffd8ab7cc1f53190efa8d4c439",
    "official_zip": "509b1af1f5b9b201a2729e81100fd51d4b51a8682b1b1cb7c54fcec17b0da9c4",
    "official_receipts": "db8a42eca28e8302457b2dcd2aa72cb4427f78160dd719ce116d5d0c42b9929e",
}
COUNTS = {("2023-24", "ML"):73, ("2023-24", "PL"):41, ("2023-24", "OU"):41,
          ("2024-25", "ML"):90, ("2024-25", "PL"):54, ("2024-25", "OU"):27}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def verified(raw, digest):
    check(sha256(raw).hexdigest() == digest, f"Digest mismatch: {digest}")
    return raw


def csv_rows(raw):
    return list(DictReader(StringIO(raw.decode("utf-8-sig"))))


def board_key(row):
    return tuple(row[k] for k in ("game_id", "date", "edition", "capture_utc",
                                  "response_sha256", "event_id"))


def unique_index(rows, key):
    indexed = {key(r): r for r in rows}
    check(len(indexed) == len(rows), "Duplicate source key")
    return indexed


def original_finals(official_zip, receipt_bytes, ids):
    receipts = json.loads(verified(receipt_bytes, DIGESTS["official_receipts"]))
    check(len(receipts) == 96, "Expected 96 official team schedule receipt records")
    finals = defaultdict(list)
    with ZipFile(official_zip) as archive:
        for receipt in receipts:
            member = receipt["file"]
            team = member.split("_")[0]
            data = verified(archive.read(member), receipt["sha256"])
            for match in json.loads(data)["games"]:
                gid = str(match["id"])
                if gid not in ids:
                    continue
                away, home = match["awayTeam"], match["homeTeam"]
                check(team in (away["abbrev"],home["abbrev"]), "Unexpected club source")
                check(match["gameState"] in ("OFF","FINAL"), "Official result is not final")
                check(match["gameType"] in (2,3), "Unsupported official game type")
                score = (away["score"],home["score"])
                check(all(type(n) is int and n >= 0 for n in score) and score[0] != score[1],
                      "Invalid official score")
                key = (match["gameDate"],match["startTimeUTC"],away["abbrev"],home["abbrev"],
                       *score,match["gameType"],match["gameOutcome"]["lastPeriodType"])
                finals[gid].append((team,key))
    check(set(finals) == ids, "Official coverage gap")
    for game in finals.values():
        check(len(game) == 2 and game[0][0] != game[1][0] and game[0][1] == game[1][1],
              "Club sources disagree")
    return {gid: matches[0][1] for gid,matches in finals.items()}


def market_probabilities(row, target_side):
    side = row["side"]
    other = row["other"]
    check({side,other} == ({"O","U"} if row["market"] == "OU" else {"A","H"}),
          "Invalid market sides")
    prices = [100 if row[k] == "EVEN" else int(row[k]) for k in ("american","other_american")]
    check(all(abs(price) >= 100 for price in prices), "Invalid American price")
    implied = [(-p)/(-p+100) if p < 0 else 100/(p+100) for p in prices]
    return implied[(side,other).index(target_side)] / fsum(implied)


def prepared_rows(paths):
    p = {k: Path(v) for k,v in paths.items()}
    for name in ("predictions_zip", "official_zip"):
        verified(p[name].read_bytes(), DIGESTS[name])
    verified_clocks = csv_rows(verified(p["clock_csv"].read_bytes(), DIGESTS["clock_csv"]))
    by_clock = unique_index(verified_clocks, lambda r: (r["game_id"],r["date"],r["track"]))
    boards = csv_rows(verified(p["boards_csv"].read_bytes(), DIGESTS["boards_csv"]))
    by_board = unique_index(boards, board_key)
    raw_markets = verified(p["market_csv"].read_bytes(), DIGESTS["market_csv"])
    market_rows = [q for q in csv_rows(raw_markets) if q["edition"] == "selected"
                   and (q["season"],q["market"]) in COUNTS and q["structural_candidate"] == "1"]
    check(Counter((r["season"],r["market"]) for r in market_rows) == COUNTS,
          "Frozen study cohort counts changed")
    expected = unique_index(market_rows,lambda r:(r["game_id"],r["market"] + "_outcome"))
    ids = {r["game_id"] for r in market_rows}
    receipt_bytes = p["official_receipts"].read_bytes()
    finals = original_finals(p["official_zip"],receipt_bytes,ids)
    with ZipFile(p["predictions_zip"]) as archive:
        content = verified(archive.read(PREDICTIONS), DIGESTS["predictions_csv"])
    archive_rows = [r for r in csv_rows(content) if (r["game_id"],r["track"]) in expected]
    forecasts = unique_index(archive_rows,lambda r:(r["game_id"],r["track"]))
    check(set(forecasts) == set(expected), "Original prediction rows are missing")
    result = []
    for k,q in sorted(expected.items()):
        r = forecasts[k]
        c = by_clock[(q["game_id"],q["date"],r["track"])]
        b = by_board[board_key(q)]
        league_date, start, away, home, ag, hg, phase, period = finals[q["game_id"]]
        check((league_date,start,away,home) == (q["date"],q["start_utc"],q["away"],q["home"]),
              "Market identity differs from official identity")
        check((league_date,start,away,home) == (r["date"],r["start_time_utc"],r["away_abbr"],r["home_abbr"]),
              "Original forecast identity differs from official identity")
        check((int(r["away_goals"]),int(r["home_goals"])) == (ag,hg), "Original outcome disagrees with both clubs")
        check(q["market"] in b["structural_candidate"].split() and q["contract_match"] == "1"
              and q["team_clock"] == "1", "Market fails frozen timing or contract")
        check(q["market"] == "OU" or b["common_clock"] == "1", "Required league timing is missing")
        year = int(r["season_end"])
        check(year in (2024,2025) and year == int(c["season_end"]), "Unexpected stage")
        check(r["validation_role"] == c["validation_role"] == ("holdout_2025" if year == 2025 else "development"),
              "Original validation role differs")
        check(r["evaluation_status"] == c["evaluation_status"] ==
              ("2025 final test" if year == 2025 else "Forward validation"),"Historical stage differs")
        check(r["game_type"] == {2:"R",3:"P"}[phase], "Original phase differs")
        check(r["champion_schema"] == c["champion_schema"] == ("1" if q["market"] == "ML" else "0") and
              r["champion_schema_selected_in"] == c["champion_schema_selected_in"] == "2023",
              "Original selected schema differs")
        for field in ("base_fit_through_season","base_calibration_through_season","prediction_fit_through_season"):
            check(int(r[field]) == int(c[field]) == year-1, "Not a prior-stage fit")
        check(r["feature_cutoff_exclusive"] == c["feature_cutoff_exclusive"] == league_date,
              "Feature cutoff differs")
        for field in ("away_history_through","home_history_through"):
            check(r[field] == c[field] and (not r[field] or r[field] < league_date), "Feature history overlaps game date")
        capture = datetime.strptime(q["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        check(capture < datetime.fromisoformat(start) and capture <= datetime.fromisoformat(q["cutoff_utc"]),
              "Quote at or after scheduled start")
        check(q["request_utc"] and q["retrieved_utc"] and q["original_url"] and
              q["event_id"] and q["market_id"] and q["price_id"] and q["other_price_id"],"Quote chain incomplete")
        check(q["forecast_issuance"] == c["issuance"] == "UNVERIFIED", "Unexpected issued forecast status")
        check(float(r["push_probability"]) == 0, "Unexpected push")
        line = {"ML":"", "PL":"-1.5", "OU":"6.5"}[q["market"]]
        check(r["line"] == q["forecast_line"] == line, "Wrong archived model line")
        bets = {q["side"]: q["handicap"], q["other"]:q["other_handicap"]}
        check(bets == {"ML":{"H":"","A":""},"PL":{"H":"-1.5","A":"+1.5"},
                       "OU":{"O":"6.5","U":"6.5"}}[q["market"]] or
              (q["market"] == "PL" and float(bets["H"]) == -1.5 and float(bets["A"]) == 1.5),
              "Wrong book side, line or handicap")
        targets = {"ML":hg > ag,"PL":hg-ag >= 2,"OU":hg+ag >= 7}
        y = int(targets[q["market"]])
        check(int(r["target"]) == y, "Official grading differs")
        model = float(r["SegmentChampion_probability"])
        check(0 < model < 1, "Original model probability outside (0, 1)")
        market = market_probabilities(q,"O" if q["market"] == "OU" else "H")
        day = date.fromisoformat(league_date)
        week = (day-timedelta(days=day.weekday())).isoformat()
        result.append({"game_id":q["game_id"],"season":q["season"],"league_date":league_date,
                       "week":week,"market":q["market"],"model":model,"no_vig":market,"observed":y,
                       "phase":phase,"last_period":period,"capture_utc":capture.isoformat(),
                       "start_utc":start,"away":away,"home":home,"official_final_away":ag,
                       "official_final_home":hg,"response_sha256":q["response_sha256"],
                       "event_id":q["event_id"],"price_ids":[q["price_id"],q["other_price_id"]]})
    return result


def logloss(p, y):
    return -log(p if y else 1-p)


def calibration_metrics(p, y):
    pp = np.array(p)
    yy = np.array(y)
    logits = logit(pp)
    n = len(p)
    fitted = None
    offset = None
    if len(set(y)) == 2:
        offset = float(brentq(lambda a: float(sum(expit(a+logits)-yy)), -100, 100))
        if len(set(p)) > 1 and max(min(v for v,a in zip(p,y) if a==0),
                                   min(v for v,a in zip(p,y) if a==1)) < min(
                                   max(v for v,a in zip(p,y) if a==0),
                                   max(v for v,a in zip(p,y) if a==1)):
            design = np.column_stack((np.ones(n),logits))
            def score(beta):
                return design.T @ (expit(design @ beta)-yy)
            fit = root(score,[0.0,1.0])
            check(fit.success and np.max(np.abs(score(fit.x))) < 1e-7, "Calibration fit failed")
            fitted = [float(x) for x in fit.x]
    return {"mean":fsum(p)/n,"brier":fsum((a-b)**2 for a,b in zip(p,y))/n,
            "log":fsum(logloss(a,b) for a,b in zip(p,y))/n,"offset_intercept":offset,
            "joint_intercept_slope":fitted}


def week_test(rows, diffs):
    blocks = defaultdict(list)
    for row,value in zip(rows,diffs):
        blocks[row["week"]].append(value)
    n,g = len(rows),len(blocks)
    mu = fsum(diffs)/n
    out = {"weeks":g,"week_counts":{k:len(v) for k,v in sorted(blocks.items())},
           "difference":mu,"interval":None,"p":None,"loo_range":None}
    if g < 2:
        return out
    omit = [(fsum(diffs)-fsum(b))/(n-len(b)) for b in blocks.values()]
    out["loo_range"] = [min(omit),max(omit)]
    var = g/(g-1)*fsum(fsum(v-mu for v in b)**2 for b in blocks.values()) / n**2
    if var > 0:
        e = sqrt(var)
        c = float(t.ppf(.975,g-1))
        out.update(interval=[mu-c*e,mu+c*e],p=float(2*t.sf(abs(mu/e),g-1)))
    return out


def summarize(rows):
    grouped = defaultdict(list)
    for r in rows:
        grouped[(r["season"],r["market"])].append(r)
    check(Counter({k:len(v) for k,v in grouped.items()}) == COUNTS,"Scoring coverage changed")
    grouped_results = {}
    for (season,market), group in sorted(grouped.items()):
        n = len(group)
        y = [r["observed"] for r in group]
        a = [r["model"] for r in group]
        b = [r["no_vig"] for r in group]
        observed = fsum(y)/n
        model_metrics, market_metrics = calibration_metrics(a,y),calibration_metrics(b,y)
        model_metrics["forecast_minus_observed"] = model_metrics["mean"]-observed
        market_metrics["forecast_minus_observed"] = market_metrics["mean"]-observed
        diffs = [logloss(p,k)-logloss(q,k) for p,q,k in zip(a,b,y)]
        bands = {}
        for name, low, high in (("below_40",0,.4),("40_to_below_60",.4,.6),("60_and_up",.6,1.0)):
            ix = [i for i,p in enumerate(b) if low <= p < high]
            bands[name] = {"n":len(ix),"model_minus_market":fsum(a[i]-b[i] for i in ix)/len(ix),
                           "observed_minus_market":fsum(y[i]-b[i] for i in ix)/len(ix)} if ix else {"n":0}
        # The protocol treats the earlier season as descriptive only.
        inference = week_test(group,diffs) if season == "2024-25" else None
        grouped_results[f"{season}|{market}"] = {
            "n":n,"weeks":len({r["week"] for r in group}),"realized":observed,
            "phase_counts":dict(Counter(r["phase"] for r in group)),
            "model":model_metrics,"market":market_metrics,"log_difference":fsum(diffs)/n,
            "brier_difference":model_metrics["brier"]-market_metrics["brier"],
            "bands":bands,"inference":inference,
        }
    rank = sorted((v["inference"]["p"] if v["inference"]["p"] is not None else 1.0,k)
                  for k,v in grouped_results.items() if v["inference"] is not None)
    running = 0.0
    for i,(p,k) in enumerate(rank):
        running = max(running,min(1.0,(len(rank)-i)*p))
        grouped_results[k]["inference"]["holm_p"] = running
    return grouped_results


def evaluate(paths):
    """Verify the pinned evidence and report the fixed six matched cohorts."""
    rows = prepared_rows(paths)
    return {"summary":summarize(rows),"matched_rows":rows}

