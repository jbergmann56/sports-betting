"""Read-only reconciliation of the locked 80 plus eight observations. Pure stdlib."""
import csv
import hashlib
import io
import json
import math
import random
from datetime import datetime
from pathlib import Path
from nhl_plan_a_80_20261220 import outcome, score, check, DAY

PINS = {
    "2026-12-20-nhl-plan-a-80.json": "ae2fc84ea2a33f1994ca043c80b8702de2b970e4bf92c92f5bbceaf728db4c8c",
    "2026-12-21-nhl-plan-a-dec20.json": "e1891bb191b0b98efd0f436d1c586a571e53d1bb4b86b7b4524eda7d34d170e9",
    "dec20_official_finals.csv": "961d5f890d944c5d4a2c63fce221d9dcb5f69ebc780b6cdaf59035bf3687959c",
}


def read(folder):
    data = []
    for name, digest in PINS.items():
        raw = (Path(folder) / name).read_bytes()
        check(hashlib.sha256(raw).hexdigest() == digest)
        data.append(json.loads(raw) if name.endswith("json") else list(csv.DictReader(io.StringIO(raw.decode()))))
    return data


def counts(base):
    sizes = base["prior_games_by_date"].copy()
    # The published sizes precede the final SJS-VAN game, but the score means include it.
    check(base["official"]["game_id"] == 2026020575 and base["official"]["status"] == "FINAL")
    sizes[base["official"]["date"]] += 1
    check(sum(sizes.values()) == base["games"] == 80 and sizes["2026-12-19"] == 9)
    return sizes


def cluster(base, key, j, extra, target):
    sizes = counts(base)
    comp = base["versus_day0"][key]
    # Invert each leave-date-out estimate using its own denominator.
    sums = {d: 80*comp["delta"][j] - (80-n)*comp["omit"][d][j] for d,n in sizes.items()}
    check(abs(math.fsum(sums.values()) - 80*comp["delta"][j]) < 1e-10)
    sizes["2026-12-20"] = len(extra)
    sums["2026-12-20"] = math.fsum(extra)
    dates = sorted(sizes)
    def mean(keys):
        return math.fsum(sums[k] for k in keys) / sum(sizes[k] for k in keys)
    check(sum(sizes.values()) == 88 and len(dates) == 12 and abs(mean(dates)-target) < 1e-12)
    rng = random.Random(20261220+j)
    draws = sorted(mean(rng.choices(dates, k=12)) for _ in range(10000))
    omit = [mean([k for k in dates if k != d]) for d in dates]
    return dict(delta=target, nominal95=[draws[249],draws[9749]], omit_range=[min(omit),max(omit)])


def analyze(base, update, finals):
    official = {str(g["game_id"]):g for g in finals}
    check(len(official) == len(finals) == 9)
    ids = set(official) - {"2026020577"}
    check(len(ids)==8 and all(g["state"] in ("FINAL","OFF") for g in finals))
    by_key = {key:{} for key in base["scores"]}
    contracts = {}
    for r in update["rows"]:
        gid = "202602"+r["game_number"]
        check(gid in ids)
        g = official[gid]
        check(datetime.fromisoformat(update["source"]["preserved_utc"]) < datetime.fromisoformat(g["start_utc"]))
        check(r["game"] == g["away"]+" @ "+g["home"])
        a,h = int(g["away_goals"]),int(g["home_goals"])
        check((a,h)==(r["away_goals"],r["home_goals"]))
        m,line = r["market"],r["line"]
        check(contracts.setdefault((gid,m),line) == line)
        key = m+" "+r["model"]
        check(gid not in by_key[key] and base["appended"][key]["version"] == r["release"])
        p = r["probabilities_win_push_loss"]
        y = outcome(m,line,a,h)
        losses = score(p,y)
        check(all(abs(x-r[k]) < 1e-12 for x,k in zip(losses,("brier_3way","log_loss_3way"))))
        if m == "OU":
            check(y != 1 and (float(line).is_integer() or p[1]==0))
        by_key[key][gid] = (losses, p[1], line)
    check(all(set(v)==ids for v in by_key.values()))
    averages, intervals, totals = {}, {}, {}
    for key,rows in by_key.items():
        means = [(80*v+math.fsum(x[0][j] for x in rows.values()))/88 for j,v in enumerate(base["scores"][key])]
        averages[key] = means
        for x,metric in zip(means,("brier_3way","log_loss_3way")):
            check(abs(x-update["augmented_scores"][key][metric])<1e-12)
        if key.startswith("OU "):
            old = base["totals"][key]
            status = (old["push_status"]*80 - math.fsum(math.log1p(-v[1]) for v in rows.values()))/88
            direction = (old["conditional"]*74 + math.fsum(v[0][1]+math.log1p(-v[1]) for v in rows.values()))/82
            check(abs(status+direction*82/88-means[1]) < 1e-12)
            lines = {}
            for line,z in old["lines"].items():
                new = [v[0] for v in rows.values() if v[2]==float(line)]
                n = z["n"]+len(new)
                lines[line] = dict(n=n,pushes=z["pushes"],means=[
                    (z["n"]*z[metric]+math.fsum(x[j] for x in new))/n
                    for j,metric in enumerate(("brier","log_loss"))])
            check(sum(v["n"] for v in lines.values())==88 and sum(v["pushes"] for v in lines.values())==6)
            for j in range(2):
                check(abs(math.fsum(v["n"]*v["means"][j] for v in lines.values())/88-means[j])<1e-12)
            totals[key] = dict(push_log_loss=status, decided_log_loss=direction, lines=lines,
                               without_7_log_loss=(88*means[1]-2*lines["7.0"]["means"][1])/86)
    for key,rows in by_key.items():
        ref = key[:3]+DAY
        if key==ref:
            continue
        intervals[key] = [cluster(base,key,j,[v[0][j]-by_key[ref][gid][0][j] for gid,v in rows.items()],
                                  averages[key][j]-averages[ref][j]) for j in range(2)]
    return dict(sha256=PINS, games_by_date={**counts(base),"2026-12-20":8}, games=88, model_rows=616,
                metric_order=["summed Brier","natural log loss"], scores=averages, versus_day0=intervals,
                totals=totals, classification="descriptive pooled, no change in authority")
