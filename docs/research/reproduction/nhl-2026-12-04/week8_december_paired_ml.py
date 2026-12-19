from pathlib import Path
import csv, hashlib, json, math, statistics, sys
from week8_contracts import paired_contracts
root = Path(sys.argv[1])
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))
ledger = root/"NHL_BETSHEET_2026-12-18/run/scoring/native/run/asof/results.csv"
assert digest(ledger) == "e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb"
results = rows(ledger)
scores = []
contract_scores = []
for folder, manifest_sha, count in [
    ("NHL-Dec03-04/final03","3217c71dcec11be845fc267e2536a192c6c1f52b71138a2af48474db06caf111",12),
    ("NHL-Dec03-04/final04","72c467bf08cdde61b892ca0b7b7bdaa7d182bf0f207a7c4775518730f45a730d",4),
    ("NHL-Dec05/Snapshot-20261205-1009/final05","938ec688bbc71df04590fd236c34d94723137ee772d9a16f5cab948f6ce00de3",12),
    ("NHL_BETSHEET_2026-12-15_to_16/scored-15","c44c0840ec7f6f41a2c51b5aaee66159a5c27a706cd1cfcbdd27f9cc775791d2",11),
    ("NHL_BETSHEET_2026-12-15_to_16/scored-16","c0d6483d8aba08c3d1bd35005796252b89f8ec1d68abc8142aab6a753cd82437",4),
]:
    date = "2026-12-" + folder[-2:]
    manifest = root/folder/"excel_delivery_manifest.json"
    assert digest(manifest) == manifest_sha
    files = json.loads(manifest.read_text(encoding="utf-8-sig"))["inputs"]
    def forecasts(name):
        rel = "native/run/scored/" + name
        path = root/folder/rel
        assert digest(path) == files[rel]
        return rows(path)
    week8 = [r for r in forecasts("week8_all.csv") if r["model"] == "Legacy SegmentChampion (research)"]
    display = [r for r in forecasts("all_scored_with_pnl.csv") if r["model"] == "Week 8 Structural"]
    day0 = forecasts("day0_all.csv")
    assert len(display) == len(week8) == 6*count
    contract_scores.extend(paired_contracts(week8, display, day0, results, date))
    for r in week8:
        assert r["date"] == date and r["feature_asof"] < date and r["feature_asof"]
        assert r["model_package_sha256"] == "88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0"
        if r["family"] != "ML":
            continue
        away, home = r["matchup"].split(" @ ")
        if r["selection"] != home:
            continue
        [shown] = [s for s in display if (s["market"],s["game"],s["selection"]) == ("ML",r["matchup"],home)]
        assert shown["forecast_version"] == r["model"] and abs(float(shown["p_win"])-float(r["probability_win"])) < 1e-12
        [ref] = [s for s in day0 if (s["date"],s["game_id"],s["market"],s["selection"],s["model"]) ==
                 (date,r["event_id"],"ML",home,"NHL-ML-DAY0-V1-2026-10-25")]
        [result] = [s for s in results if (s["date"],s["away"],s["home"]) == (date,away,home)]
        assert result["source"] == "https://api-web.nhle.com/v1/score/"+date
        assert int(result["home_goals"]) != int(result["away_goals"])
        won = int(result["home_goals"]) > int(result["away_goals"])
        scores.append((date,r["event_id"],won,float(r["probability_win"]),float(ref["model_p_win"])))
assert len(set(r[1] for r in scores)) == len(scores) == 43
for window in ("early","later","all"):
    group = [r for r in scores if window=="all" or (r[0]<"2026-12-10")== (window=="early")]
    print(window,len(group),sum(r[2] for r in group))
    for i in (3,4):
        print(statistics.mean((r[i]-r[2])**2 for r in group),
              statistics.mean(-math.log(r[i] if r[2] else 1-r[i]) for r in group))

for market in ("PL", "OU"):
    contracts = [r for r in contract_scores if r[2] == market]
    assert len(contracts) == len({r[1] for r in contracts}) == 43
    for window in ("early", "later", "all"):
        group = [r for r in contracts if window == "all" or (r[0] < "2026-12-10") == (window == "early")]
        counts = [sum(r[3] == outcome for r in group) for outcome in range(3)]
        print(market, window, counts, "Week 8 and Day-0 Brier/log loss",
              [round(statistics.mean(r[i] for r in group), 6) for i in range(4, 8)])
