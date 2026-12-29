"""Frozen V15 inputs and paired edition changes. No grading or prospective observations."""
from collections import Counter,defaultdict
from contextlib import closing
from datetime import date,datetime
from hashlib import sha256
import json
import math
from pathlib import Path
import sqlite3
import subprocess
import sys
from zipfile import ZipFile

import count_v6_training as fitted
import v11_boards as b
from v11_boards import HERE,local,records,sel,csv_report,write_once
import v11_count_engine as engine

PLAN = "1933bf52aa6e01e9608d13cfadc01b8b2cf421612f43ded128e685cec1e94810"
MANIFEST = "5e99761263ddcf5256905920d877cec2e5b051d4ec18ef9031a690fe2d7d61fe"
EDITION = "d2c280626025c2d973af1696a231394637df495b1bcc402f873d81ec4eb5ad59"
TRANSFER = "ac4b3d34ecbbc0c23f569db060943798a32350a7ea0c30683361cf47c1d4eca0"
FIELDS = list(fitted.FEATURES)
DEFAULT = Path.home()/"Documents/ChatGPT/Gambling/outputs/NHL_V11_FROZEN_REPLAY_20261229T1644Z/Scripts/python.exe"


def unique(rows,key):
    result = {key(r):r for r in rows}
    if len(result)!=len(rows):
        raise ValueError("Duplicate identity")
    return result


def official():
    manifest = json.loads(local(HERE/"v11_history_manifest.json",MANIFEST))
    games = {}
    with ZipFile(HERE/"v11_history_schedules.zip") as z:
        assert len(manifest)==12 and sorted(z.namelist())==sorted(r["file"] for r in manifest)
        for receipt in manifest:
            name = receipt["file"]
            body = z.read(name)
            assert sha256(body).hexdigest()==receipt["sha256"]
            assert receipt["url"].split("?")[0]=="https://api-web.nhle.com/v1/schedule/"+name[:-5]
            if name=="2026-12-14.json":
                assert receipt["sha256"]==sel.FINALS
            else:
                assert datetime.fromisoformat(receipt["retrieved_utc"]).tzinfo
            for day in json.loads(body)["gameWeek"]:
                assert day["date"]<"2026-12-21"
                if day["date"]>=sel.END:
                    continue
                for r in day["games"]:
                    a,h = r["awayTeam"],r["homeTeam"]
                    k = day["date"],a["abbrev"],h["abbrev"]
                    assert k not in games and r["season"]==20262027 and r["gameType"]==2
                    assert r["gameState"] in ("FINAL","OFF")
                    games[k] = (str(r["id"]),str(a["score"]),str(h["score"]),r["gameOutcome"]["lastPeriodType"],
                                r["startTimeUTC"])
    assert len(games)==len({r[0] for r in games.values()})==558
    return games


def chronology(rows,day):
    hist = defaultdict(list)
    for r in sorted(rows,key=lambda q:q["date"]):
        d = r["date"]
        if d>=day:
            raise ValueError("Same-day or later result")
        for side,other in (("home","away"),("away","home")):
            team = r[side]
            if hist[team] and hist[team][-1][0]==d:
                raise ValueError("Multiple team games on one date")
            hist[team].append((d,int(r[side+"_goals"]),int(r[other+"_goals"]),r["evidence"]))
    return hist


def verify_history(raw,files,day,receipt,games):
    state_h = files["state_snapshot/nhl.sqlite"]
    assert state_h==receipt["state_snapshot_sha256"]["nhl.sqlite"]
    results = records(raw[files["run/asof/results.csv"]])
    prov = records(raw[files["run/asof/result_provenance.csv"]])
    state = json.loads(raw[files["run/asof/state_receipt.json"]])
    assert state["cutoff_exclusive"]==day and state["games"]==len(prov) and not state["coverage_certified"]
    with closing(sqlite3.connect(":memory:")) as cx:
        cx.deserialize(raw[state_h])
        cx.execute("PRAGMA trusted_schema=OFF")
        cx.execute("PRAGMA query_only=ON")
        imports = dict(cx.execute("SELECT sha,imported_utc FROM imports WHERE kind='results'"))
        cx.row_factory = sqlite3.Row
        data = [{k:"" if v is None else str(v) for k,v in dict(x).items()} for x in cx.execute("SELECT * FROM games")]
    for item in data:
        item["away_goals"]=item.pop("ag")
        item["home_goals"]=item.pop("hg")
    assert sel.rows_key(data)==sel.rows_key(prov)
    assert sel.rows_key(results)==sel.rows_key([{k:r[k] for k in results[0]} for r in prov])
    seen = unique(prov,lambda r:(r["date"],r["away"],r["home"]))
    missing = {k for k in games if k[0]<day}-seen.keys()
    if missing:
        assert day=="2026-12-16" and receipt["started_utc"].startswith("2026-12-15")
        assert len(missing)==11 and {k[0] for k in missing}=={"2026-12-15"}
        assert datetime.fromisoformat(receipt["started_utc"])<min(datetime.fromisoformat(games[k][4]) for k in missing)
    imported,verified = [],{}
    for k,r in seen.items():
        gid,away,home,outcome,scheduled = games[k]
        assert (r["away_goals"],r["home_goals"],r["outcome"])==(away,home,outcome)
        assert r["official_id"] in ("",gid)
        key = r["raw_sha"]
        stamp = datetime.fromisoformat(imports[key])
        assert stamp.tzinfo and datetime.fromisoformat(scheduled)<stamp<datetime.fromisoformat(receipt["started_utc"])
        imported.append(stamp)
        if r["evidence"]=="NHL_NATIVE_HTTP_CAPTURE":
            if key not in verified:
                feed = json.loads(raw[key])
                assert feed["currentDate"]==k[0]
                verified[key] = unique(feed["games"],lambda z:str(z["id"]))
            game = verified[key][gid]
            assert game["gameState"] in ("OFF","FINAL")
            assert (game["awayTeam"]["abbrev"],game["homeTeam"]["abbrev"])==k[1:]
            assert (game["awayTeam"]["score"],game["homeTeam"]["score"])==(int(away),int(home))
    counts = Counter(r["evidence"] for r in prov)
    assert counts["NHL_NATIVE_HTTP_CAPTURE"]==state["native_http_evidence"]
    return chronology(prov,day),dict(history=len(prov),through=max(k[0] for k in seen),omitted=len(missing),
        omitted_ids=" ".join(sorted(games[k][0] for k in missing)),last_import=max(imported).isoformat(),
        native=counts["NHL_NATIVE_HTTP_CAPTURE"],user_unverified=counts["USER_SUPPLIED_NHL_JSON_UNVERIFIED"],
        staging=counts["ARCHIVED_STAGING"],state_sha256=state_h,results_sha256=files["run/asof/results.csv"],
        provenance_sha256=files["run/asof/result_provenance.csv"])


def feature(board,day,prior,hist,stored):
    a,h = board["away"],board["home"]
    assert (stored["away"],stored["home"],stored["date"],stored["event_id"])==(a,h,day,board["game_id"])
    assert stored["feature_cutoff_exclusive"]==day and stored["game_type"]=="R"
    assert int(stored["season_week"])==1+(date.fromisoformat(day)-date(2026,9,29)).days//7>7
    v,refs = {},Counter()
    for side,club in (("away",a),("home",h)):
        past = hist[club]
        if len(past)<10 or past[-1][0]>=day:
            raise ValueError("Insufficient or later history")
        refs.update(row[3] for row in past[-10:])
        assert stored[side+"_history_through"]==past[-1][0]
        rest = (date.fromisoformat(day)-date.fromisoformat(past[-1][0])).days
        block = dict(games_before=len(past),days_since_game=rest,back_to_back=int(rest==1))
        for n in (5,10):
            for j,name in ((1,"gf"),(2,"ga")):
                block[name+"_last"+str(n)] = sum(r[j] for r in past[-n:])/n
        for name,value in block.items():
            field = side+"_"+name
            assert value==float(stored[field])
            v[field] = value
    def env(n):
        return sum(v[side+"_"+metric+"_last"+str(n)] for metric in ("gf","ga") for side in ("home","away"))/2
    def implied(n):
        assert abs(n)>=100
        return 1/(1+(n/100 if n>0 else 100/abs(n)))
    left,right = board["quote_away"],board["quote_home"]
    assert left["total_line"]==right["total_line"] and (left["total_side"],right["total_side"])==("O","U")
    p,q = implied(left["total_price"]),implied(right["total_price"])
    values = [env(10),env(5)-env(10),(v["home_gf_last10"]+v["away_ga_last10"])/2,
              (v["away_gf_last10"]+v["home_ga_last10"])/2,prior[h]+prior[a],abs(prior[h]-prior[a]),
              v["home_days_since_game"]-v["away_days_since_game"],v["home_back_to_back"]+v["away_back_to_back"],
              0,0,float(left["total_line"]),p/(p+q)]
    return values,refs


def replay(python,blocks,binary):
    stats,beta = fitted.frozen(binary)
    assert sha256(binary).hexdigest()==engine.PIN
    config = json.dumps(dict(names=FIELDS,blocks=blocks),allow_nan=False).encode()+b"\n"
    cmd = [str(python),"-I","-W","error",str(HERE/"v11_count_engine.py")]
    p = subprocess.run(cmd,input=config+binary,stdout=subprocess.PIPE,check=True)
    mus = json.loads(p.stdout)
    for rows,pred in zip(blocks,mus,strict=True):
        for row,mu in zip(rows,pred,strict=True):
            logmu = beta[-1]+math.fsum(w*(x-c)/s for x,c,s,w in zip(row,stats[:,1],stats[:,3],beta[:-1],strict=True))
            assert abs(math.exp(logmu)-mu)<1e-12
    return mus


def validate_prob(rows,mean,line):
    sides = unique(rows,lambda r:r["selection"])
    assert set(sides)=={"Over","Under"}
    error = 0.
    for side,r in sides.items():
        assert r["model_version"]==sel.V15 and float(r["line"])==line
        win,push = b.poisson(mean,side,line)
        observed = [float(r["model_p_"+k]) for k in ("win","push","loss")]
        assert all(math.isfinite(x) and x>=0 for x in observed)
        error = max(error,abs(float(r["expected_goals"])-mean),
                    *(abs(x-y) for x,y in zip(observed,[win,push,1-win-push],strict=True)))
    if error>=1e-12:
        raise ValueError("Saved V15 forecast mismatch")
    return error


def controls(old,new):
    # Fixed order: history first, then total, then price. Also measure each in isolation.
    return [old,new, new[:10]+old[10:],old[:10]+[new[10],old[11]],old[:11]+[new[11]],new[:11]+[old[11]]]


def run(home,python):
    if not __debug__:
        raise RuntimeError("Require assertions")
    local(HERE.parents[1]/"decisions/2026-12-29-nhl-v11-feature-protocol.md",PLAN)
    _,_,editions,_,_,transfer = b.run(home)
    for ledger,k,pin in ((editions,"editions",EDITION),(transfer,"transfer",TRANSFER)):
        assert csv_report(ledger).encode()==local(HERE/f"v11_boards_{k}.csv",pin)
    with closing(sqlite3.connect(sel.DB.as_uri()+"?mode=ro",uri=True)) as db:
        raw,_,_ = sel.catalog(db)
        pins,_ = b.assets(db,raw)
        required = dict(x.split("==") for x in raw[pins["requirements.txt"]].decode().splitlines() if x)
        assert engine.REQUIRED==required
        assert b"model['pipeline'].predict(X)" in raw[pins["pipeline/score.py"]]
        assert b"days_since_game" in raw[pins["pipeline/structural.py"]]
        prior = {r["team_abbr"]:float(r["srs"]) for r in records(raw[pins["models/PRIOR_SRS_FROZEN.csv"]])}
        assert len(prior)==32
        games = official()
        blocks,dates,groups,by_date = [],[],[],defaultdict(dict)
        selected = {t["receipt_sha256"] for t in transfer}
        for edition in editions:
            h,day = edition["receipt_sha256"],edition["date"]
            prefix = edition["path"].removesuffix("daily_receipt.json")
            receipt = json.loads(raw[h])
            files = {k[len(prefix):]:v for k,v in db.execute("SELECT stage_path,source_sha256 FROM md_run_inputs "
                    "WHERE run_id=?",(edition["run_id"],)) if k.startswith(prefix)}
            history,meta = verify_history(raw,files,day,receipt,games)
            board = json.loads(raw[files["intake/board.json"]])
            scored = {k.removeprefix("run/scored/"):d for k,d in files.items() if k.startswith("run/scored/")}
            features = records(raw[scored["v15_features.csv"]])
            saved = records(raw[scored["pregame_features.csv"]])
            preds = records(raw[scored["v15_all.csv"]])
            assert len(preds)==2*len(board)
            role = "TRANSFER" if h in selected else ("DUPLICATE" if day==sel.START else "SUPERSEDED")
            if role=="SUPERSEDED":
                assert edition["edition"]=="superseded"
            meta.update(date=day,edition=role,run_id=edition["run_id"],receipt_sha256=h,started=edition["started_utc"],
                        pregame_sha256=scored["pregame_features.csv"],inputs_sha256=scored["v15_features.csv"],
                        forecasts_sha256=scored["v15_all.csv"],games=len(board),issued="UNVERIFIED")
            dates.append(meta)
            group,block = [],[]
            for r,pre,ft in zip(board,saved,features,strict=True):
                x,refs = feature(r,day,prior,history,pre)
                assert list(ft)==["game"]+FIELDS and ft["game"]==r["game_id"]
                assert x==[float(ft[k]) for k in FIELDS]
                entries = [t for t in preds if t["game_id"]==r["game_id"]]
                assert datetime.fromisoformat(edition["started_utc"])<datetime.fromisoformat(r["start_utc"])
                info = dict(date=day,edition=role,receipt_sha256=h,game=r["game_id"],
                            away_through=pre["away_history_through"],home_through=pre["home_history_through"],
                            native_in_20=refs["NHL_NATIVE_HTTP_CAPTURE"],user_in_20=refs["USER_SUPPLIED_NHL_JSON_UNVERIFIED"],
                            staging_in_20=refs["ARCHIVED_STAGING"],**dict(zip(FIELDS,x,strict=True)))
                group.append((info,entries))
                block.append(x)
                if role!="DUPLICATE":
                    by_date[r["game_id"]][role]=x
            blocks.append(block)
            groups.append(group)
    assert len(blocks)==8 and sum(map(len,blocks))==52 and len(by_date)==35
    matched = {k:v for k,v in sorted(by_date.items()) if "SUPERSEDED" in v}
    assert len(matched)==12
    more = [controls(e["SUPERSEDED"],e["TRANSFER"]) for e in matched.values()]
    mus = replay(python,blocks+more,raw[pins[b.V15]])
    verified,changes = [],[]
    for group,pred in zip(groups,mus[:len(groups)],strict=True):
        for (info,entries),mu in zip(group,pred,strict=True):
            error = validate_prob(entries,mu,info["market_total_line"])
            verified.append(dict(**info,expected_goals=mu,max_error=error))
    for (k,versions),vals in zip(matched.items(),mus[len(groups):],strict=True):
        old,new = versions["SUPERSEDED"],versions["TRANSFER"]
        a,z,hist,line,price,both = vals
        assert abs(z-a-(hist-a)-(both-hist)-(z-both))<1e-12
        for role,value in (("SUPERSEDED",a),("TRANSFER",z)):
            row, = [r for r in verified if r["game"]==k and r["edition"]==role]
            assert abs(value-row["expected_goals"])<1e-12
        changed = [f for f,x,y in zip(FIELDS,old,new,strict=True) if x!=y]
        changes.append(dict(game=k,old_line=old[10],new_line=new[10],old_market=old[11],new_market=new[11],
            features=" ".join(changed),old_mean=a,new_mean=z,mean_change=z-a,history_first=hist-a,
            then_line=both-hist,then_price=z-both,line_alone=line-a,price_alone=price-a))
    return dates,verified,changes


if __name__=="__main__":
    for k,rows in zip(("chronology","games","changes"),run(Path.home(),sys.argv[1] if len(sys.argv)>1 else DEFAULT),strict=True):
        write_once("v11_features_"+k,csv_report(rows))
