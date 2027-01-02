"""Read-only A3 probability diagnostics. Private inputs stay local."""
from collections import defaultdict
import csv
from datetime import datetime
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import random
from statistics import fmean
from zipfile import ZipFile

DAY = "Day-0 Champion"
CHECK = "2026-12-20-nhl-plan-a-80.json"
BASE = "NHL_Plan_A_79_Games_2026-12-19.zip"
PINS = {CHECK: "ae2fc84ea2a33f1994ca043c80b8702de2b970e4bf92c92f5bbceaf728db4c8c",
        BASE: "c5fd5007cf07cbf6afcd96e8e78b0933e04b5d03e8e03f2e7ef62535537af52a"}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def checked(data, expected):
    require(sha256(data).hexdigest() == expected, "digest")
    return data


def forecasts(folder, results):
    ref = json.loads(checked((results/CHECK).read_bytes(), PINS[CHECK]))
    pins = dict(PINS)
    sizes = dict(ref["prior_games_by_date"])
    sizes["2026-12-19"] += 1
    with ZipFile(io.BytesIO(checked((folder/BASE).read_bytes(), pins[BASE]))) as z:
        pins["results.json"] = ref["pins"]["results.json"]
        prior = json.loads(checked(z.read("results.json"), pins["results.json"]))
        pins["season.json"] = prior["pins"]["season.json"]
        season = json.loads(checked(z.read("season.json"), pins["season.json"]))

    def source(name, root=folder):
        pins[name] = prior["pins"][name]
        return checked((root/name).read_bytes(), pins[name])

    alias = {"LA":"LAK", "NJ":"NJD", "SJ":"SJS", "TB":"TBL"}
    finals = {}
    for stamp, a, x, h, y in season:
        d = datetime.strptime(stamp,"%b %d, %Y").date().isoformat()
        if d in sizes:
            game = alias.get(a,a) + " @ " + alias.get(h,h)
            require((d,game) not in finals and x != y, "duplicate or tied result")
            finals[d,game] = (int(x),int(y))
    require(finals["2026-12-06","BUF @ SEA"] == (3,5), "official correction")
    cal = json.loads(source("2026-12-19-nhl-plan-a-market-calibration.json",results))
    for g in cal["official_outcomes"]["games"]:
        require(finals[g["date"],g["game"]] == (g["away_goals"],g["home_goals"]), "NHL outcome")
    ext = json.loads(source("2026-12-19-nhl-plan-a-expansion-input.json",results))
    for g in ext["slate"]:
        if g["goals"] is None:
            require(g["id"] == ref["official"]["game_id"] and g["game"] == "SJS @ VAN"
                    and ref["official"]["status"] == "FINAL", "pending game")
            goals = ref["official"]["goals"]
        else:
            require(g["status"] == "FINAL", "live")
            goals = g["goals"]
        finals[ext["date"],g["game"]] = tuple(goals)
    # The earlier Colorado forecast lacked five prior results, excluded at lock.
    del finals["2026-12-07","COL @ NYI"]
    require(len(finals) == 80, "population")
    versions = {k:v["version"] for k,v in ref["appended"].items()}
    chronology = {}
    panel = {}
    middle = "NHL_POST_DEC05_RUN_EVIDENCE_2026-12-06_to_10.zip"
    late = {r["date"]:r["archive"] for r in cal["source_records"]} | {ext["date"]:ext["archive"]}
    post = source(middle)
    for d,n in sizes.items():
        day = int(d[-2:])
        if day <= 5:
            name = "NHL_BETSHEET_"+d+("_UPDATED_WITH_GS" if day == 5 else "")+".json"
            source_doc = json.loads(source(name))
            if day == 3:
                receipt = source_doc["native_receipts"][0]
                rows = [r for r in source_doc["rows"] if r["slate_date"] == d]
            else:
                receipt = source_doc.get("native_receipt",source_doc.get("receipt"))
                rows = source_doc.get("all_rows",source_doc.get("all_records"))
            require(receipt["started_utc"] == prior["runs"][d+"_recovered"]["start"], "vintage")
            require(receipt["outputs"]["all_scored_with_pnl.csv"] ==
                    prior["runs"][d+"_recovered"]["receipt_output"], "receipt mismatch")
        elif day <= 8:
            name = middle
            run = d+{6:"_original",7:"_updated",8:"_with_GS"}[day]
            with ZipFile(io.BytesIO(post)) as z:
                def member(path):
                    key = "runs/"+run+"/"+path
                    pins[key] = prior["pins"][key]
                    return checked(z.read(key),pins[key])
                receipt = json.loads(member("daily_receipt.recovered.json"))
                data = member("run/scored/all_scored_with_pnl.csv")
                checked(data, receipt["outputs"]["all_scored_with_pnl.csv"])
                rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
            require(receipt["started_utc"] == prior["runs"][run]["start"], "vintage")
            require(prior["runs"][run]["same_day"] == prior["runs"][run]["missing_prior"] == 0, "history")
        else:
            name = late[d]
            prefix = d+("/daily/" if day == 19 else "/")
            with ZipFile(io.BytesIO(source(name))) as z:
                def read(path):
                    data = z.read(prefix+path)
                    pins[prefix+path] = sha256(data).hexdigest()
                    return data
                receipt = json.loads(read("daily_receipt.json"))
                features = list(csv.DictReader(io.StringIO(read("run/scored/pregame_features.csv").decode("utf-8-sig"))))
                require(len(features) == n and all(f["feature_cutoff_exclusive"] == d and
                        "1900" < f[t+"_history_through"] < d for f in features for t in ("away","home")), "cutoff")
                rows = csv.DictReader(io.StringIO(read("run/scored/all_scored.csv").decode("utf-8-sig")))
        require(receipt["date"] == d and not receipt["live_certified"] and receipt["frozen_assets_verified"], "receipt")
        start = datetime.fromisoformat(receipt["started_utc"])
        pairs = defaultdict(list)
        starts = []
        for r in rows:
            title = r["market"]+" "+r["model"]
            if title not in versions:
                continue
            require(r["forecast_version"] == versions[title] and (d,r["game"]) in finals, "release or game")
            starts.append(datetime.fromisoformat(r["start_utc"]))
            pairs[r["game"],title].append((r["selection"].split()[0],r["line"],float(r["p_win"]),float(r["p_push"])))
        require(start < min(starts) and len(pairs) == n*7, "timing or size")
        if d == ext["date"]:
            require(start < min(datetime.fromisoformat(x["start_utc"]) for x in ext["slate"]), "schedule")
        chronology[d] = dict(archive=name, games=n, start=start.isoformat(), first_recorded=min(starts).isoformat())
        for (game,title),rows2 in pairs.items():
            market = title[:2]
            names = ["Over","Under"] if market == "OU" else game.split(" @ ")
            require(len(rows2) == 2 and {r[0] for r in rows2} == set(names), "sides")
            a,b = sorted(rows2,key=lambda r:names.index(r[0]))
            line = 0 if market == "ML" else float(a[1])
            if market != "ML":
                require(line == float(b[1])*(1 if market == "OU" else -1), "line")
            p = (a[2],a[3],b[2])
            require(abs(sum(p)-1) < 1e-10 and min(p) >= 0 and abs(b[3]-a[3]) < 1e-10, "probabilities")
            require((market == "OU" and line.is_integer()) or p[1] < 1e-12, "illegal push")
            x,y = finals[d,game]
            margin = x+y-line if market == "OU" else x-y+line
            panel[d,game,title] = (line,p,0 if margin>0 else 1 if margin==0 else 2)
    for d,g in finals:
        for title in versions:
            require(panel[d,g,title][0] == panel[d,g,title[:3]+DAY][0], "match")
    return panel,ref,dict(inputs=pins, chronology=chronology, versions=versions,
                          panel_sha256=sha256(json.dumps(sorted(panel.items()),separators=(",",":")).encode()).hexdigest())


def binary(p,y):
    require(0 <= p <= 1 and y in (0,1), "binary")
    return (p,(p-y)**2,-math.log(p if y else 1-p))


def summarize(rows):
    return dict(n=len(rows),dates=len({r[0] for r in rows}),events=sum(r[1] for r in rows),
                observed=fmean(r[1] for r in rows),expected=math.fsum(r[2] for r in rows),
                predicted=fmean(r[2] for r in rows),brier=fmean(r[3] for r in rows),log=fmean(r[4] for r in rows))


def contrast(rows,base):
    require(len(rows)==len(base) and all(a[:2]==b[:2] and a[5]==b[5] for a,b in zip(rows,base)), "paired")
    parts = defaultdict(list)
    for a,b in zip(rows,base):
        parts[a[0]].append((a[3]-b[3],a[4]-b[4]))
    days = sorted(parts)
    totals = {d:(len(parts[d]),*(math.fsum(col) for col in zip(*parts[d]))) for d in days}

    def delta(sample):
        n = sum(totals[d][0] for d in sample)
        return [math.fsum(totals[d][i] for d in sample)/n for i in (1,2)]

    out = dict(delta=delta(days))
    if len(days)>2:
        rng = random.Random(20261219)
        draws = [delta(rng.choices(days,k=len(days))) for _ in range(10000)]
        out["nominal95"] = [[sorted(col)[i] for i in (249,9749)] for col in zip(*draws)]
        out["omit"] = {d:delta([k for k in days if k!=d]) for d in days}
    return out


def analyze(private, results):
    panel,ref,out = forecasts(Path(private),Path(results))
    groups = defaultdict(lambda:defaultdict(list))
    replay = defaultdict(list)
    for (d,g,title),(line,p,y) in sorted(panel.items()):
        key = title[:2]
        model = title[3:]
        replay[title].append((sum((v-(i==y))**2 for i,v in enumerate(p)),-math.log(p[y])))
        if key == "OU" and line.is_integer():
            row = (d,y==1,*binary(p[1],y==1),g)
            groups["push_integer"][model].append(row)
            groups["push_"+str(line)][model].append(row)
        if y != 1:
            row = (d,y==0,*binary(p[0]/(1-p[1]),y==0),g)
            groups[key+"_direction"][model].append(row)
            if key == "OU":
                groups["direction_"+str(line)][model].append(row)
    out["replay"] = {k:list(map(fmean,zip(*v))) for k,v in replay.items()}
    for title,expected in ref["scores"].items():
        require(len(replay[title])==80 and max(abs(x-y) for x,y in zip(out["replay"][title],expected))<1e-10, title)
    for model in groups["push_integer"]:
        old = ref["totals"]["OU "+model]
        require(abs(summarize(groups["push_integer"][model])["log"]*38/80-old["push_status"])<1e-10, "status")
        require(abs(summarize(groups["OU_direction"][model])["log"]-old["conditional"])<1e-10, "direction")
    out["diagnostics"] = {key:{m:summarize(rows) | ({"vs_day0":contrast(rows,models[DAY])}
                          if m!=DAY else {}) for m,rows in models.items()} for key,models in groups.items()}
    out["push_attribution"] = {}
    for model in groups["push_integer"]:
        if model == DAY:
            continue
        by_line = {}
        for k in ("push_6.0","push_7.0"):
            lines = out["diagnostics"][k]
            by_line[k] = lines[DAY]["n"]*(lines[DAY]["log"]-lines[model]["log"])
        gain = sum(by_line.values())
        out["push_attribution"][model] = dict(
            total_log_gain_by_line=by_line, share_from_seven=by_line["push_7.0"]/gain,
            push_gain_per_game=gain/80,
            direction_gain_per_game=74/80*(ref["totals"]["OU "+DAY]["conditional"]-
                                           ref["totals"]["OU "+model]["conditional"]))
    return out
