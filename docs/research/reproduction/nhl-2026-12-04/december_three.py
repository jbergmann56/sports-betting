"""DEC-OU-03. Reconcile archived vectors against independent official schedules."""
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from statistics import mean
import json
import math
import sqlite3
import subprocess
import sys

import week8_editions as w
from week8_editions import s

GIT = "66d9f2d40e5091ab741f5073bf648354b32c074e"
PINS = {
    "19-nhl-plan-a-market-calibration":"85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16",
    "19-nhl-plan-a-expansion":"0b52ebcd3cae73cf026cc5231f1a25fb072cba66fbd1205c6fd434418de97580",
    "19-nhl-plan-a-expansion-input":"364e6f4af3cc93b5b4b0ad77307df0582df4308fa241f3c6820e02e10d06deb2",
    "20-nhl-plan-a-80":"ae2fc84ea2a33f1994ca043c80b8702de2b970e4bf92c92f5bbceaf728db4c8c",
}
SCHEDULES = {"07":"646ced5fff1db0a1dee3434b0224e96da71e1d7aeaf402f8fcec4a18218237f0","14":s.FINALS}
V15_HASH = "88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff"
MODELS = {"Day-0 Champion":s.DAY, "Week 8 Structural":w.LEGACY, "V15 Conditional Count":s.V15}
SHORT = ("day0","week8","v15")
DEC = "2026-12-"
FIRST,LAST = DEC+"11",DEC+"19"
OMITTED = (DEC+"18","CHI @ OTT")


def fixtures():
    for name,h in PINS.items():
        raw = subprocess.check_output(["git","show",GIT+":docs/research/results/"+DEC+name+".json"])
        yield json.loads(w.check(raw,h))


def official(root):
    games = {}
    for suffix,h in SCHEDULES.items():
        p = root/"NHL_V15_SCHEDULE_20261229T1645Z"/(DEC+suffix+".json")
        assert json.loads(p.with_suffix(".receipt").read_bytes())["sha256"] == h
        for b in json.loads(w.check(p.read_bytes(),h))["gameWeek"]:
            day = b["date"]
            if FIRST <= day <= LAST:
                for g in b["games"]:
                    a,t = g["awayTeam"],g["homeTeam"]
                    k = day,a["abbrev"]+" @ "+t["abbrev"]
                    assert k not in games and g["gameState"] in ("FINAL","OFF") and a["score"]!=t["score"]
                    games[k] = (str(g["id"]),a["score"],t["score"],g["startTimeUTC"])
    assert len(games)==len({g[0] for g in games.values()})==66
    return games


def score(p,y):
    assert len(p)==3 and all(0<=x<=1 for x in p) and abs(sum(p)-1)<1e-9 and y in (0,1,2)
    sq = [(x-(i==y))**2 for i,x in enumerate(p)]
    ll = -math.log(p[y]) if p[y] else math.inf
    return dict(ranked=(sq[0]+sq[2])/2,full=sum(sq),log=ll,
                push_sq=sq[1],other_sq=sq[0]+sq[2],push_log=ll if y==1 else 0.,
                other_log=ll if y!=1 else 0.)


def assemble(games,k,source,line,forecasts,run,**extra):
    day,game = k
    gid,a,h,start = games[k]
    assert datetime.fromisoformat(run)<datetime.fromisoformat(start)
    assert line>0 and (line*2).is_integer() and set(forecasts)==set(MODELS)
    y = 0 if a+h>line else 2 if a+h<line else 1
    dt = date.fromisoformat(day)
    result = dict(date=day,week=str(dt-timedelta(days=dt.weekday())),game=game,game_id=gid,
                  goals=a+h,line=line,outcome=("Over","Push","Under")[y],evidence=source,
                  run_start=run,scheduled=start,**extra)
    for name,short in zip(MODELS,SHORT):
        p = forecasts[name]
        assert line.is_integer() or p[1]==0
        for field,x in zip(("over","push","under"),p):
            result[short+"_"+field] = x
        for field,x in score(p,y).items():
            result[short+"_"+field] = x
    return result


def historical(games):
    old,exp,inp,end = fixtures()
    assert {r["model"]:r["forecast_version"] for r in old["releases"] if r["market"]=="OU"}==MODELS
    assert exp["pins"]["NHL_OU_CONDITIONAL_COUNT_V6.joblib"]==V15_HASH
    assert len(old["feature_chronology"])==3
    for f in old["feature_chronology"]:
        assert f["feature_cutoff_exclusive"]==f["date"]
        assert all("1900"<f[t+"_history_through"]<f["date"]
                   for t in ("max_home","max_away"))
    refs = {r["date"]:r for r in old["source_records"]+[inp]}
    runs = {day:stamp for day,stamp,n in exp["vintages"]}
    assert set(refs)==set(runs)=={FIRST,DEC+"12",DEC+"13",LAST}
    for day,r in refs.items():
        assert r["archive_sha256"]==exp["pins"][r["archive"]]
        if day!=LAST:
            assert runs[day]==r["run_started_utc"] and r["quote_status"]=="SAVED_INPUT_UNVERIFIED"
    assert end["pins"][inp["archive"]]==inp["archive_sha256"]
    slate = {r["game"]:r for r in inp["slate"]}
    ledger,lines = defaultdict(dict),{}
    for r in old["observations"]+exp["added_observations"]:
        if r["market"]!="OU":
            continue
        k = day,game = r["date"],r["game"]
        name = r["model"]
        gid,a,h,start = games[k]
        assert name not in ledger[k] and lines.setdefault(k,r["line"])==r["line"]
        assert (a,h)==(r["away_goals"],r["home_goals"])
        if day!=LAST:
            assert r["selection"]=="Over" and r["forecast_version"]==MODELS[name]
            assert gid=="202602"+r["official_game_number"]
        else:
            row = slate[game]
            assert row["status"]=="FINAL" and (str(row["id"]),row["goals"],row["start_utc"])==(gid,[a,h],start)
        p = [r[field] for field in ("p_win","p_push","p_loss")]
        ledger[k][name] = p
        if day!=LAST:
            y = ("win","push","loss").index(r["outcome"])
            assert y==(0 if a+h>r["line"] else 2 if a+h<r["line"] else 1)
            for metric,field in (("full","brier_3way"),("log","log_loss_3way")):
                assert abs(score(p,y)[metric]-r[field])<1e-12
    k = LAST,"SJS @ VAN"
    off = end["official"]
    assert k not in ledger and off["status"]=="FINAL"
    assert (str(off["game_id"]),*off["goals"])==games[k][:3]
    for market,name,p,line in exp["ungraded_probabilities"]:
        if market=="OU":
            row = end["appended"]["OU "+name]
            assert row["version"]==MODELS[name] and name not in ledger[k] and p==row["p"]
            assert lines.setdefault(k,line)==line==row["line"] and sum(off["goals"])<line and row["outcome"]==2
            ledger[k][name] = p
    rows = []
    for key,forecasts in ledger.items():
        day = key[0]
        rows.append(assemble(games,key,"Git fixture",lines[key],forecasts,runs[day],
                             source_sha256=refs[day]["archive_sha256"],source_rehashed=0))
    assert len(rows)==30
    for name,short in zip(MODELS,SHORT):
        subset = [r for r in rows if r["date"]==LAST and r["game"]!=k[1]]
        original = exp["metrics"]["OU "+name]["new"]
        assert len(subset)==original["n"]==8
        for metric,value in zip(("full","log"),original["mean"]):
            assert abs(mean(r[short+"_"+metric] for r in subset)-value)<1e-12
    return rows

def native(games,db):
    ids = s.records(s.local(Path("../../results/2026-12-26-nhl-v11-output-identities.csv"),s.OUTPUTS))
    scores = s.records(s.local(Path("../../results/2026-12-26-nhl-v11-retrospective-totals.csv"),s.SCORES))
    previous = s.records(s.local(Path("week8_editions_games.csv"),
                                "fb7a47aa9bf3807c0084bee00365b43b6e6f9d7e5fd4555ba4eb47227bf75fa8"))
    active,files = {},{}
    for item in ids:
        bundle,obsolete = w.archived(db,item)
        day = item["run_id"].split("_")[3]
        w.verify(bundle,day)
        assert json.loads(bundle[w.S+"audit.json"])["v15_artifact_sha256"]==V15_HASH
        if obsolete:
            continue
        if day in active:
            assert item["run_id"]==active[day]["run_id"]
            assert all(item[k]==active[day][k] for k in ("v15_csv_sha256","day0_csv_sha256"))
            assert bundle[w.S+"week8_all.csv"]==files[day][w.S+"week8_all.csv"]
            continue
        active[day],files[day] = item,bundle
    assert len(active)==5
    sides = w.normalize(files,{(d,*g.split(" @ ")):v[:3] for (d,g),v in games.items()})
    rows = []
    for day,item in active.items():
        h = item["v15_csv_sha256"]
        path = item["receipt_path"].rsplit("/",1)[0]+"/"+w.S+"v15_all.csv"
        assert list(db.execute("select source_sha256 from md_run_inputs where run_id=? and stage_path=?",
                               (item["run_id"],path)))==[(h,)]
        parts = list(db.execute("select chunk_no,data from md_source_file_chunks where sha256=? order by chunk_no",(h,)))
        assert [n for n,b in parts]==list(range(len(parts)))
        raw = s.records(w.check(b"".join(b for n,b in parts),h))
        run = json.loads(files[day]["daily_receipt.json"])["started_utc"]
        assert len(raw)==int(item["audit_v15_rows"])==2*int(item["audit_games"])
        for game in sorted({v["game"] for v in raw}):
            key = day,game
            gid = games[key][0]
            quotes,prob = [],[]
            for i,side in enumerate(("Over","Under")):
                native,v,_ = sides[day,gid,"OU",i]
                d = native["day0"]
                z, = [r for r in raw if r["game"]==game and r["selection"]==side]
                assert z["date"]==day and z["game_id"]==d["game_id"] and z["model_version"]==s.V15
                assert z["market"]=="OU" and int(z["american_odds"])==int(d["american_odds"])
                assert float(z["line"])==float(d["line"]) and d["selection"]==side
                quotes.append(z["american_odds"])
                prob.append([(float(a),float(c),float(b)) for a,b,c in (*v,w.vector(z,"model_p_","loss"))])
            for over,under in zip(*prob):
                assert max(abs(a-b) for a,b in zip(over,reversed(under)))<1e-9
            r = assemble(games,key,"SQLite native",float(d["line"]),dict(zip(MODELS,prob[0])),run,
                         source_sha256=h,source_rehashed=1,over_price=quotes[0],under_price=quotes[1],
                         run_id=item["run_id"],event_id=d["game_id"])
            ref, = [x for x in scores if x["game_id"]==gid]
            assert ref["run_id"]==item["run_id"] and ref["league_date"]==day
            assert float(ref["total_line"])==r["line"] and int(ref["final_goals"])==r["goals"]
            for model in ("day0","v15"):
                assert abs(float(ref[model+"_rps"])-r[model+"_ranked"])<1e-12
            prior, = [x for x in previous if x["edition"]=="refreshed" and x["market"]=="OU" and x["game_id"]==gid]
            for model in ("day0","week8"):
                for field in ("ranked","log","full"):
                    k = model+"_"+field
                    assert abs(float(prior[k])-r[k])<1e-8
            rows.append(r)
    assert len(rows)==len(scores)==35
    return rows

def summarize(label,rows,equal=False):
    days = sorted(set(x["date"] for x in rows))
    def average(field):
        if equal:
            return mean(mean(r[field] for r in rows if r["date"]==d) for d in days)
        return mean(r[field] for r in rows)
    for model in SHORT:
        out = dict(group=label,model=model,n=len(rows),dates=len(days),pushes=sum(r["outcome"]=="Push" for r in rows),
                   expected_pushes=sum(r[model+"_push"] for r in rows),
                   mean_push=average(model+"_push"),
                   observed_push=average("push_ind"))
        for field in ("ranked","full","log","push_sq","other_sq","push_log","other_log"):
            out[field] = average(model+"_"+field)
            out[field+"_delta"] = out[field]-average("day0_"+field)
        yield out


def study():
    s.local(Path("../../decisions/2026-12-29-nhl-december-three-model-protocol.md"),
            "5df6476fe89e1387d09ce2310dbf132977af4da41c681378a7fe706ec4373993")
    s.local(Path("week8_editions.py"),"3e75c3be57f5f9a0fecd3e502cf343977110eb218abc4a30e93eb8eafb7aa48a")
    s.local(Path("v11_selection.py"),"a2e26b3a7066c2bb6d483ea852e7cce3983374e555aa028658f7d9f50eb2f08c")
    games = official(w.ROOT)
    archived = historical(games)
    for model,value in zip(SHORT,(.24608087195512138,.25056947711413924,.23638706026824483)):
        assert abs(mean(r[model+"_ranked"] for r in archived)-value)<1e-12
    with closing(sqlite3.connect(s.DB.as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("BEGIN")
        verified = native(games,db)
    rows = sorted(archived+verified,key=lambda r:r["game_id"])
    assert len(rows)==len({r["game_id"] for r in rows})==65
    assert {(r["date"],r["game"]) for r in rows}==games.keys()-{OMITTED}
    assert [n for d,n in sorted(Counter(r["date"] for r in rows).items())]==[4,13,4,5,11,4,8,7,9]
    for r in rows:
        r["push_ind"] = int(r["outcome"]=="Push")
    result = list(summarize("games",rows))+list(summarize("equal dates",rows,True))
    for key in ("date","week","evidence","line"):
        for val in sorted(set(r[key] for r in rows)):
            result.extend(summarize(key+" "+str(val),[r for r in rows if r[key]==val]))
    for integer in (True,False):
        result.extend(summarize("integer" if integer else "half",[r for r in rows if r["line"].is_integer()==integer]))
    for r in result:
        assert abs(r["other_sq_delta"]-2*r["ranked_delta"])<1e-12
        for kind,metric in (("sq","full"),("log","log")):
            assert abs(r["push_"+kind+"_delta"]+r["other_"+kind+"_delta"]-r[metric+"_delta"])<1e-12
    return rows,result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    rows,stats = study()
    for r in stats:
        if not r["group"].startswith(("date ","line ")):
            print(r["group"],r["model"],r["n"],r["pushes"],*[round(r[k],6) for k in (
                "expected_pushes","ranked","ranked_delta","full","full_delta","log","log_delta","push_sq_delta","push_log_delta")])
    if "--save" in sys.argv:
        s.write_once("december_three_games",s.csv_report(rows))
        s.write_once("december_three_summary",s.csv_report(stats))
