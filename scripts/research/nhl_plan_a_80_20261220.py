"""Update the pinned 79-game sufficient statistics with one official final."""
import csv
import datetime
import hashlib
import io
import json
import math
from pathlib import Path
import random
from zipfile import ZipFile

DAY = "Day-0 Champion"
WEEK = "Week 8 Structural"
V15 = "V15 Conditional Count"
SIZES = dict(zip(["2026-12-%02d" % i for i in (2,3,4,5,6,7,8,11,12,13,19)],
                 [3,12,4,12,6,3,10,4,13,4,8]))
PINS = {
    "NHL_Plan_A_79_Games_2026-12-19.zip": "c5fd5007cf07cbf6afcd96e8e78b0933e04b5d03e8e03f2e7ef62535537af52a",
    "results.json": "271ca087ad0a5a34c6d83a0fea0170a647ac339051f11ab58428ef52cc2cf3dc",
    "NHL_Run_Evidence_2026-12-19.zip": "c7f09b1c7a3645f9574e08ce1266ae2371556c23813838d3c2a9c56fe13d4c98",
    "all_scored.csv": "7352d04b5c78f46068518bad8ce183929e4de13cd4b98690bd3be9faaa1dcec7",
    "pregame_features.csv": "05dd2a55e7a4b5d64aadd1b75c7b69ff8680c5b3589b7f5586b0350b6e9ca152",
    "daily_receipt.json": "16acb51c36648971571f8482bb622b5659a384aada5cefdcfe5cc54519f77732",
    "v15_all.csv": "444d3dceefac08ba931b679c7fa8752559fab83b9c9550da7e22bca0a2d585e8",
    "gs_spec.json": "1de7d224c69962dfb2e9cd6fa5aba4246a66f3bd25289d948e81807e906cd456",
    "2026-12-19-nhl-plan-a-expansion.json": "0b52ebcd3cae73cf026cc5231f1a25fb072cba66fbd1205c6fd434418de97580",
    "2026-12-19-nhl-plan-a-expansion-input.json": "364e6f4af3cc93b5b4b0ad77307df0582df4308fa241f3c6820e02e10d06deb2",
    "2026-12-19-nhl-plan-a-market-calibration.json": "85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16",
}
FINAL = dict(game_id=2026020575, date="2026-12-19", away="SJS", home="VAN", goals=[2,1],
             status="FINAL", source="https://www.nhl.com/gamecenter/sjs-vs-van/2026/12/19/2026020575")


def check(value):
    if not value:
        raise ValueError("Failed Plan A evidence check")


def pinned(name, data):
    check(hashlib.sha256(data).hexdigest() == PINS[name])
    return data


def score(p, y):
    check(len(p) == 3 and min(p) >= 0 and abs(sum(p)-1) < 1e-12 and p[y] > 0)
    return [math.fsum((x-(i == y))**2 for i,x in enumerate(p)), -math.log(p[y])]


def outcome(m, line, away, home):
    check(m in ("ML","PL","OU") and away != home)
    x = away+home-line if m == "OU" else away-home+(line or 0)
    return 0 if x > 0 else 1 if x == 0 else 2


def inputs(folder, results):
    def archive(name):
        return ZipFile(io.BytesIO(pinned(name, (folder/name).read_bytes())))

    with archive("NHL_Plan_A_79_Games_2026-12-19.zip") as z:
        prior = json.loads(pinned("results.json", z.read("results.json")))
    with archive("NHL_Run_Evidence_2026-12-19.zip") as z:
        def get(name):
            path = "2026-12-19/daily/" + ("" if name == "daily_receipt.json" else "run/scored/")
            return pinned(name, z.read(path+name))
        def rows(name):
            return list(csv.DictReader(io.StringIO(get(name).decode("utf-8-sig"))))
        table = rows("all_scored.csv")
        constituent = [r for r in rows("v15_all.csv") if r["selection"] == "Over"]
        spec = json.loads(get("gs_spec.json"))
        features = rows("pregame_features.csv")
        receipt = json.loads(get("daily_receipt.json"))
    def research(suffix):
        name = "2026-12-19-nhl-plan-a-" + suffix + ".json"
        check(prior["pins"][name] == PINS[name])
        return json.loads(pinned(name, (results/name).read_bytes()))
    cal, ext, summary = map(research, ["market-calibration","expansion-input","expansion"])
    g, = [r for r in ext["slate"] if r["goals"] is None]
    check(g["id"] == FINAL["game_id"] and g["game"] == "SJS @ VAN" and g["status"] == "PENDING")
    check(summary["paired_games"] == 29 and not any(r["game"] == g["game"] for r in summary["added_observations"]))
    start = datetime.datetime.fromisoformat(receipt["started_utc"])
    check(start < min(datetime.datetime.fromisoformat(r["start_utc"]) for r in ext["slate"]))
    check(receipt["intake"]["observed_utc"] is None and not receipt["live_certified"])
    check(len(features) == 9 and {f["away"]+" @ "+f["home"] for f in features} == {r["game"] for r in ext["slate"]})
    check(all(f["feature_cutoff_exclusive"] == FINAL["date"] and f["game_type"] == "R"
              and "1900" < f[t+"_history_through"] < FINAL["date"]
              for f in features for t in ("away","home")))
    versions = {(x["market"],x["model"]):x["forecast_version"] for x in cal["releases"]}
    new = {}
    for m,model,p,line in summary["ungraded_probabilities"]:
        row, = [r for r in table if r["game"] == g["game"] and r["market"] == m and r["model"] == model
                and r["selection"].split()[0] == ("Over" if m == "OU" else "SJS")]
        check(row["forecast_version"] == versions[m,model])
        check(line == (float(row["line"]) if row["line"] else None) == {"ML":None,"PL":-1.5,"OU":6.5}[m])
        check(float(row["p_win"]) == p[0] and float(row["p_push"]) == p[1] == 0)
        y = outcome(m,line,*FINAL["goals"])
        new[m+" "+model] = dict(score=score(p,y), outcome=y, line=line, p=p, version=versions[m,model])
    check(len(new) == 7 and set(new) == set(prior["primary"]["scores"]))
    check(len(constituent) == len(set(spec["game_ids"])) == len(spec["game_ids"]) == 9)
    check({r["game_id"] for r in constituent} == set(spec["game_ids"]) == {f["event_id"] for f in features})
    check(all(r["model_version"] == versions["OU",V15] for r in constituent))
    check(len({r["id"] for r in ext["slate"]}) == len(ext["slate"]) == 9)
    check(all(r["status"] == "FINAL" for r in ext["slate"] if r != g))
    goals = sum(sum(r["goals"]) for r in ext["slate"] if r != g) + sum(FINAL["goals"])
    direct = [r for r in table if r["market"] == "GS Total"]
    check(sorted(r["selection"] for r in direct) == ["Over","Under"])
    check(all(float(r["line"]) == 53.5 and r["forecast_version"] == "V15-INDEPENDENT-POISSON"
              and float(r["p_push"]) == 0 for r in direct))
    gs = dict(goals=goals, line=53.5, release="V15-INDEPENDENT-POISSON", eligible_prices=False)
    for key in ("expected_goals","line"):
        mu = math.fsum(float(r[key]) for r in constituent)
        under = math.fsum(math.exp(-mu)*mu**k/math.factorial(k) for k in range(54))
        if key == "expected_goals":
            check(all(abs(float(r["p_win"])-(under if r["selection"] == "Under" else 1-under)) < 1e-11
                      for r in direct))
        gs[key+"_sum"] = dict(mu=mu, over=1-under, scores=score([1-under,0,under],0 if goals>53.5 else 2))
    return prior, new, receipt["started_utc"], gs


def blocks(record, extra):
    # Invert leave-date-out means to recover paired loss sums, never game rows.
    sums = {}
    for d,n in SIZES.items():
        sums[d] = [79*x-(79-n)*y for x,y in zip(record["full"]["delta"],record["leave_date_out"][d])]
    for j in range(2):
        check(abs(math.fsum(v[j] for v in sums.values())-79*record["full"]["delta"][j]) < 1e-10)
        sums[FINAL["date"]][j] += extra[j]
    return sums


def intervals(sums):
    dates = sorted(SIZES)
    sizes = dict(SIZES)
    sizes[FINAL["date"]] += 1
    def mean(keys):
        n = sum(sizes[d] for d in keys)
        return [math.fsum(sums[d][j] for d in keys)/n for j in range(2)]
    rng = random.Random(20261219)
    draws = [mean(rng.choices(dates,k=11)) for _ in range(10000)]
    return dict(delta=mean(dates), nominal95=[[sorted(col)[i] for i in (249,9749)] for col in zip(*draws)],
                omit={d:mean([k for k in dates if k != d]) for d in dates})


def analyze(private, results):
    prior, new, start, gs = inputs(Path(private), Path(results))
    base = prior["primary"]
    check(base["n"] == sum(SIZES.values()) == 79 and base["dates"] == len(SIZES))
    scores, comparison, split = {}, {}, {}
    for name, r in base["scores"].items():
        ref = name[:3]+DAY
        added = new[name]["score"]
        scores[name] = [(79*x+y)/80 for x,y in zip(r["full"]["mean"],added)]
        if name != ref:
            extra = [x-y for x,y in zip(added,new[ref]["score"])]
            c = intervals(blocks(r,extra))
            endpoint = prior["sjs_endpoint"][name]["away_or_over_wins" if new[name]["outcome"] == 0 else "away_or_over_loses"]
            for j in range(2):
                check(abs(c["delta"][j]-endpoint[j]) < 1e-11)
            comparison[name] = c
        if name.startswith("OU "):
            old = base["decomposition"][name[3:]]
            a, seven = old["all"], old["by_line"]["7.0"]
            check(a["decided"] == 73 and seven["n"] == 2 and new[name]["p"][1] == 0)
            push = 79*a["status_per_game"]/80
            side = (73*a["side_per_decision"]+added[1])/74
            check(abs(push+74/80*side-scores[name][1]) < 1e-11)
            split[name] = dict(push_status=push, conditional=side,
                               without_7=(80*scores[name][1]-2*seven["combined"])/78,
                               brier_without_7=(80*scores[name][0]-2*r["lines"]["7.0"]["mean"][0])/78,
                               lines={k:dict(n=v["n"]+int(k=="6.5"), pushes=v["n"]-v["decided"],
                                      brier=(v["n"]*r["lines"][k]["mean"][0]+(added[0] if k=="6.5" else 0))/(v["n"]+int(k=="6.5")),
                                      log_loss=(v["n"]*v["combined"]+(added[1] if k=="6.5" else 0))/(v["n"]+int(k=="6.5")))
                                      for k,v in old["by_line"].items()})
            for j,metric in enumerate(("brier","log_loss")):
                check(abs(sum(l["n"]*l[metric] for l in split[name]["lines"].values())/80-scores[name][j]) < 1e-11)
    for name,c in comparison.items():
        check(all(abs(x-y-d) < 1e-11 for x,y,d in zip(scores[name],scores[name[:3]+DAY],c["delta"])))
    return dict(classification="retrospective aggregate update only", metric_order=["Brier","log loss"],
                pins=PINS, official=FINAL, transcription_sha256=hashlib.sha256(json.dumps(FINAL,sort_keys=True).encode()).hexdigest(),
                start=start, prior_games_by_date=SIZES, appended=new, games=80, model_rows=560,
                scores=scores, versus_day0=comparison, totals=split, dec19_gs=gs)
