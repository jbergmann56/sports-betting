"""Audit the December V11 archival calculations. No odds collection, EV or outcome grading."""
from bisect import bisect_right
from collections import Counter,defaultdict
from contextlib import closing
from datetime import datetime
from decimal import Decimal,localcontext
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import math
import re
import sqlite3
from zipfile import ZipFile

import numpy as np
import gs_v13_margin as v
import v11_selection as sel
from v11_selection import HERE, local, records, csv_report, write_once

PROTOCOL = "b4b1d0e577a6d77647938b65e9acbe0838d6716ee88dc51b4b5da84f85fccc06"
PINS = "cf4f47ff60d205ee15ccb25176ecd3e66706fcb6a271717e04e755cd19b1bee1"
ARCHIVE = "9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a"
CHRON = "85ed190e51e12c5d5c7fb872c182c03630407f702371edb2d7f85928e502ccab"
COVER = "2d41a501099a4a544b69265cef85fb250cfbf6e01e57768e227a6fd9030c47f9"
EXTENDED = "9c614ea864bb3c317f1e691451b6a463c1c977200664b387bbb0c55e94c88067"
RELEASE = "NHL_V11_BETSHEET_AUTHORITY_20261128"
GS = "models/grand_salami/"
DAY0 = "models/FROZEN_day0_production.py"
V15 = "models/NHL_OU_CONDITIONAL_COUNT_V6.joblib"
AWAY,HOME = "Away Goals","Home Goals"
SIDES = {"GS Spread":(AWAY,HOME),"GS ML":(AWAY,HOME),"GS Total":("Over","Under")}
EXTRA = """
SELECT sha256,original_name,provenance,bytes,chunk_count FROM md_source_files
WHERE registered_utc<='2026-12-29T13:13:54.025243+00:00'
AND (upper(provenance) LIKE '%NHL%' OR upper(parent_member_path) LIKE '%NHL%')
AND sensitivity IN ('MODEL_INTERNAL','PUBLIC_MARKET') AND original_name NOT LIKE 'ledgers/%'
ORDER BY sha256"""


def assets(db,raw):
    p = json.loads(local(HERE.parents[3]/"gambling/betsheets/nhl/v11_runtime_pins.json",PINS))
    assert p["source_archive_sha256"]==ARCHIVE
    pins = p["runtime_files"]
    mentions = records(local(HERE/"october_version_mentions.csv",sel.src.MENTIONS))
    stems = {r["literal_identifier"].removesuffix("_v0.1") for r in mentions}|{"SEGMENT_ROUTER"}
    markers = sel.src.prepare(sorted(stems))
    added = []
    for h,name,provenance,size,n in db.execute(EXTRA):
        if h in raw:
            continue
        parts = list(db.execute("SELECT chunk_no,data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no",(h,)))
        b = sel.src.checked(parts,h,n,size)
        raw[h] = b
        clean = re.sub(rb"[^a-z0-9]",b"",b.lower())
        hits = sorted(k for k in sel.MARKERS if k.encode() in clean)
        assert not sel.src.matches(b,markers) and set(hits)<={"week8","poissontotal"}
        if h in pins.values():
            assert pins[name]==h and ARCHIVE in provenance
        added.append(dict(source=name,sha256=h,size=size,exact_hits=0,screen=" ".join(hits)))
    assert len(added)==27 and sum(r["size"] for r in added)==613813
    assert sha256("".join(r["sha256"]+"\n" for r in added).encode()).hexdigest()==EXTENDED
    for k in (DAY0,V15,GS+"margin_pmf.json",GS+"training_2621.csv","pipeline/grand_salami.py","pipeline/gs_state.py"):
        h = pins[k]
        assert sha256(raw[h]).hexdigest()==h
        prov, = db.execute("SELECT provenance FROM md_source_files WHERE sha256=?",(h,)).fetchone()
        assert ARCHIVE in prov and k in prov
    assert b"sha=st.digest(raw+b'\\0'+raw_rows)" in raw[pins["pipeline/gs_state.py"]]
    return pins,added


def training(home,raw,pins):
    pm = json.loads(raw[pins[GS+"margin_pmf.json"]])
    train = records(raw[pins[GS+"training_2621.csv"]])
    assert pm["status"]=="RECONSTRUCTED_FROM_EQUIVALENT_COUNT_AND_REPLAY_NOT_ORIGINAL_BYTES"
    assert pm["support"]==list(range(-12,13)) and pm["edges"]==[0,*v.CUTS,1] and pm["shrinkage"]==100
    folder = home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED"
    assert pm["source_archive"]=="NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip" and pm["source_member"]==v.V3
    path = folder/pm["source_archive"]
    assert sha256(path.read_bytes()).hexdigest()==pm["source_archive_sha256"]
    ledger = [r for r in v.load(home/"Downloads",folder) if r["status"]=="TRAIN"]
    with ZipFile(path) as z:
        source = v.indexed(z,v.V3)
    ids = {r["game_id"]:r for r in ledger}
    assert len(train)==len(ids)==len({r["game_id"] for r in train})==pm["training_games"]==2621
    assert len({r["date"] for r in train})==pm["training_dates"]==360
    changed = []
    hist = defaultdict(Counter)
    for r in train:
        i = r["game_id"]
        a,g = source[i],ids[i]
        for key in r.keys()-{"market_away_no_vig"}:
            assert r[key]==a[key]
        p,q = r["market_away_no_vig"],a["market_away_no_vig"]
        if p!=q:
            changed.append(abs(float(p)-float(q)))
        assert abs(float(p)-float(q))<=1e-15 and v.bucket(float(p))==v.bucket(float(q))==g["bucket"]
        assert g["date"]==r["date"] and g["margin"]==int(r["home_goal_margin"])
        hist[g["bucket"]][-g["margin"]]+=1
    assert len(changed)==612 and [sum(hist[i].values()) for i in range(5)]==pm["counts"]
    np.testing.assert_array_equal(v.fit(ledger)[0],pm["pmfs"])
    pool = sum(hist.values(),Counter())
    exact = {}
    for k,group in hist.items():
        weights = {m:group[m]*len(train)+100*pool[m] for m in pm["support"]}
        exact[k] = {m:Fraction(n,sum(weights.values())) for m,n in weights.items() if n}
        assert sum(exact[k].values())==1
        for m,p in zip(pm["support"],pm["pmfs"][k],strict=True):
            assert abs(p-float(exact[k].get(m,0)))<1e-15
    return exact,dict(rows=len(train),dates=pm["training_dates"],first=min(r["date"] for r in train),
        last=max(r["date"] for r in train),changed_strings=len(changed),max_abs_difference=max(changed),
        changed_bins=0,verified_cells=125,training_sha256=pins[GS+"training_2621.csv"],
        pmf_sha256=pins[GS+"margin_pmf.json"],scorer_sha256=pins["pipeline/grand_salami.py"])


def match_contracts(spec,board,day):
    if spec["date"]!=day or spec["all_games_official_required"] is not True or spec["full_slate_confirmed"] is not True:
        raise ValueError("Missing full-slate condition")
    ids = spec["game_ids"]
    if len(ids)!=len(board) or len(ids)!=len(set(ids)) or set(ids)!={g["game_id"] for g in board}:
        raise ValueError("Incomplete membership")
    rows = spec["contracts"]
    if Counter((r["market"],r["selection"]) for r in rows)!=Counter((k,s) for k in SIDES for s in SIDES[k]):
        raise ValueError("Need all six unique contracts")
    terms = {(r["market"],r["selection"]):r for r in rows}
    for market,(a,b) in SIDES.items():
        x,y = (terms[market,s].get("line") for s in (a,b))
        if market=="GS ML":
            if x is not None or y is not None:
                raise ValueError("ML with line")
        elif not all(isinstance(t,(float,int)) and math.isfinite(t) and (2*t)%1==0 for t in (x,y)):
            raise ValueError("Invalid line")
        elif (market=="GS Spread" and x!=-y) or (market=="GS Total" and (x!=y or x<=0)):
            raise ValueError("Inconsistent lines")
    return terms


def convolve(hist,buckets):
    dist = {0:Fraction(1)}
    for k in buckets:
        nxt = defaultdict(Fraction)
        for m,a in dist.items():
            for n,b in hist[k].items():
                nxt[m+n]+=a*b
        dist = nxt
    assert sum(dist.values())==1 and min(dist.values())>=0 and max(map(abs,dist))<=12*len(buckets)
    return dist


def margin(dist,side,line):
    sign = 1 if side==AWAY else -1
    return (float(sum(p for m,p in dist.items() if sign*m+line>0)),
            float(sum(p for m,p in dist.items() if sign*m+line==0)))


def poisson(mean,side,line):
    with localcontext() as ctx:
        ctx.prec = 60
        mu = Decimal(str(mean))
        mass = (-mu).exp()
        below = Decimal(0)
        for i in range(math.ceil(line)):
            below+=mass
            mass*=mu/(i+1)
        push = mass if line==int(line) else Decimal(0)
        return float(below if side=="Under" else 1-below-push),float(push)


def verify_games(board,inputs,day,schedule,d0,v15):
    official = {g["awayTeam"]["abbrev"]+"@"+g["homeTeam"]["abbrev"]:g for g in schedule}
    assert len(board)==len(inputs)==len(official)==len(schedule)==len({r["game_id"] for r in board})
    assert len(v15)==2*len(board) and len(d0)==12*len(board)
    checked = []
    for r,u in zip(board,inputs,strict=True):
        key = r["away"]+"@"+r["home"]
        i = "NHL:"+day+":"+key
        g = official[key]
        assert g["season"]==20262027 and g["gameType"]==2 and g["gameState"] in ("OFF","FINAL")
        assert r["game_id"]==i and all(r[k]==u[k] for k in ("game_id","away","home","quote_away","quote_home","start_utc"))
        assert g["startTimeUTC"]==r["start_utc"]==u["schedule_start_utc"]
        assert u.get("official_game_id")== (None if day==sel.END else g["id"])
        assert u["book_time_basis"]=="EXPLICIT_CT_PASTE"
        lag = (datetime.fromisoformat(u["book_start_utc"])-datetime.fromisoformat(r["start_utc"])).total_seconds()
        sides = [q for q in v15 if q["game_id"]==i]
        assert len(sides)==2 and {q["selection"] for q in sides}=={"Over","Under"}
        mu, = {float(q["expected_goals"]) for q in sides}
        assert math.isfinite(mu) and mu>0
        for q in sides:
            side = r["quote_away" if q["selection"]=="Over" else "quote_home"]
            assert q["market"]=="OU" and q["model_version"]==sel.V15 and q["date"]==day
            assert float(q["line"])==side["total_line"] and float(q["american_odds"])==side["total_price"]
        main = [q for q in d0 if q["game_id"]==i and q["model_version"]=="NHL-ML-DAY0-V1-2026-10-25"]
        assert len(main)==2 and all(q["date"]==day and q["start_utc"]==r["start_utc"] for q in main)
        prices = [r["quote_"+s]["ml_price"] for s in ("away","home")]
        assert all(isinstance(x,int) and abs(x)>=100 for x in prices)
        assert {q["selection"]:float(q["american_odds"]) for q in main}==dict(zip((r["away"],r["home"]),prices))
        a,h = map(v.implied,prices)
        bucket = bisect_right(v.CUTS,a/(a+h))
        checked.append(dict(game_id=g["id"],local_key=i,official_start=r["start_utc"],display_offset_seconds=int(lag),
                            ml_bin=bucket,expected_goals=mu))
    return checked


def check_rows(rows,terms,spec,dist,mean,first):
    assert len(rows)==len(terms)==6 and {(r["market"],r["selection"]) for r in rows}==set(terms)
    out = []
    for r in rows:
        m,s = r["market"],r["selection"]
        q = terms[m,s]
        line = q.get("line")
        assert (float(r["line"]) if r["line"] else None)==line
        assert int(r["american_odds"])==q["american_odds"] and abs(q["american_odds"])>=100
        assert r["role"]=="RESEARCH" and r["start_utc"]==first
        assert r["quote_status"]==spec["quote_status"]=="USER_PASTED_UNAUTHENTICATED"
        assert r["quote_source"]==spec["source"]
        if m=="GS Total":
            assert r["forecast_version"]=="V15-INDEPENDENT-POISSON"
            assert r["scoring_status"]=="INDEPENDENT_POISSON_RESEARCH_NOT_GS_CHAMPION"
            w,t = poisson(mean,s,line)
        else:
            assert r["forecast_version"]=="GS-DAY0-V1-RECONSTRUCTED"
            assert r["scoring_status"]=="RECONSTRUCTED_FROZEN_MARGIN_RESEARCH"
            w,t = margin(dist,s,line or 0)
        dw,dt = abs(float(r["p_win"])-w),abs(float(r["p_push"])-t)
        assert max(dw,dt)<1e-12 and 0<=w<=1-t<=1
        out.append(dict(market=m,side=s,line=line,release=r["forecast_version"],archived_win=r["p_win"],
                        archived_push=r["p_push"],checked_win=w,checked_push=t,win_error=dw,push_error=dt))
    for m in SIDES:
        a,b = [z for z in out if z["market"]==m]
        assert a["checked_push"]==b["checked_push"]
        assert abs(a["checked_win"]+b["checked_win"]+a["checked_push"]-1)<1e-13
    return out


def transfers(raw,ledger,chain,prior):
    parents = [r["sha256"] for r in chain]
    receipts = [json.loads(raw[h]) for h in (
        "533f0135013970c134871fdc963852be45186f0a5d262e8dd04e11fe7ba1e413",
        "71c00e7a3e539d8ab59693da947015e4be619c0b323c57c584d62a5cc690bf6b")]
    for r in receipts:
        assert r["format"]=="nhl-r4-transfer/1" and r["release_id"]==RELEASE
        assert r["parent_state_sha256"]==r["child_state"]["parent_sha256"]==parents[0]
        assert r["child_state"]["sha256"]==parents[1] and not r["model_promotion"]
        assert r["snapshots"]==receipts[0]["snapshots"] and len(r["snapshots"])==5
        assert {entry["run_id"] for entry in r["runs"]}=={z["run_id"] for z in ledger}
    out = []
    for record in receipts[0]["snapshots"]:
        day = record["date"]
        a, = [r for r in ledger if day==r["date"] and r["started_utc"]==record["scored_started_utc"]]
        cover, = [r for r in prior if day==r["date"]]
        assert a["run_id"]==cover["run_id"] and a["raw_sha256"]==record["board_raw_sha256"]
        assert record["scoring_dir"].endswith("/"+a["path"].removesuffix("/daily_receipt.json"))
        assert record["observed_utc_recorded"] is None
        assert record["ingested_utc"]==cover["board_ingestion_bound"]
        assert record["archive"]["forecasts_sha256"]==cover["individual_sha256"]
        assert record["archive"]["positive_signals"]==cover["stored_rows"]
        assert record["games"]==a["games"]
        if day==sel.END:
            assert record["gs_archive"]=="NOT_ARCHIVED: run has no Grand Salami spec"
        else:
            assert record["gs_archive"]["sha256"]==a["calculated_snapshot"]==cover["gs_snapshot_id"]
            assert record["gs_archive"]["rows"]==6
        out.append(dict(date=day,path=a["path"],run_id=a["run_id"],receipt_sha256=a["receipt_sha256"],
                        selected_snapshot=a.get("calculated_snapshot",""),transfer_copies=2,
                        transfer_finished_utc=receipts[0]["finished_utc"],repeat_finished_utc=receipts[1]["finished_utc"],
                        issuance="UNVERIFIED",book_time="UNVERIFIED"))
    return out


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE.parents[1]/"decisions/2026-12-29-nhl-v11-gs-contract-protocol.md",PROTOCOL)
    with closing(sqlite3.connect(sel.DB.as_uri()+"?mode=ro",uri=True)) as db,closing(sqlite3.connect(":memory:")) as state:
        _,chain,prior,_ = sel.run(db,state,home)
        assert csv_report(prior).encode()==local(HERE/"v11_selection_coverage.csv",COVER)
        db.rollback()
        raw,_,_ = sel.catalog(db)
        pins,added = assets(db,raw)
        hist,trained = training(home,raw,pins)
        reg = db.execute("SELECT sport,artifact_status FROM model_releases WHERE release_id=?",(RELEASE,)).fetchone()
        assert reg[0].upper()=="NHL" and reg[1]=="PARTIAL"
        assert list(db.execute("SELECT role,scoring_authority,wagering_authorized FROM model_release_status "
                               "WHERE release_id=?",(RELEASE,)))==[("CHALLENGER",0,0)]
        stored = {d:(h,json.loads(spec),json.loads(rows)) for d,h,spec,rows in state.execute(
            "SELECT date,sha,spec_json,rows_json FROM gs_snapshots WHERE date BETWEEN ? AND ?",(sel.START,sel.END))}
        results = HERE.parents[1]/"results"
        ids = records(local(results/"2026-12-26-nhl-v11-output-identities.csv",sel.OUTPUTS))
        chronology = records(local(results/"2026-12-26-nhl-v11-native-receipt-chronology.csv",CHRON))
        attempts = {r["receipt_sha256"]:r for r in chronology if r["execution_status"]=="COMPLETE_OFFLINE_RESEARCH"}
        assert len(attempts)==len(ids)==8 and len(chronology)==11
        saved = (home/"Documents/ChatGPT/Gambling/outputs/NHL_V11_FINALS_20261226T061008Z/schedule.json").read_bytes()
        assert sha256(saved).hexdigest()==sel.FINALS
        schedules = {r["date"]:r["games"] for r in json.loads(saved)["gameWeek"]}
        ledger,contracts,games = [],[],[]
        seen = {}
        for entry in ids:
            run_id,h = entry["run_id"],entry["receipt_sha256"]
            path = entry["receipt_path"]
            a = attempts[h]
            day,label = a["receipt_date"],a["registration_edition_label"]
            assert (a["run_id"],a["stage_path"])==(run_id,path)
            assert list(db.execute("SELECT release_id FROM md_run_releases WHERE run_id=?",(run_id,)))==[(RELEASE,)]
            group = dict(db.execute("SELECT stage_path,source_sha256 FROM md_run_inputs WHERE run_id=?",(run_id,)))
            manifest = json.loads(raw[group["PIN_MANIFEST.json"]])
            assert manifest["run_id"]==run_id and manifest["release_id"]==RELEASE
            assert {r["path"]:r["sha256"] for r in manifest["files"]}=={k:d for k,d in group.items() if k!="PIN_MANIFEST.json"}
            prefix = path.removesuffix("daily_receipt.json")
            files = {k[len(prefix):]:d for k,d in group.items() if k.startswith(prefix)}
            sc = {k.removeprefix("run/scored/"):d for k,d in files.items() if k.startswith("run/scored/")}
            assert files["daily_receipt.json"]==h
            r = json.loads(raw[h])
            intake = r["intake"]
            assert r["date"]==day and r["status"]==a["execution_status"] and r["started_utc"]==a["started_utc"]
            assert r["quote_status"]=="SAVED_INPUT_UNVERIFIED" and not r["live_certified"] and not r["mutates_authority"]
            assert intake==json.loads(raw[files["intake/receipt.json"]]) and intake["observed_utc"] is None
            assert intake["raw_sha256"]==files["intake/raw.json"] and intake["normalized_sha256"]==files["intake/board.json"]
            assert r["outputs"]["audit.json"]==entry["audit_sha256"]==sc["audit.json"]
            assert sc["day0_all.csv"]==entry["day0_csv_sha256"] and sc["v15_all.csv"]==entry["v15_csv_sha256"]
            audit = json.loads(raw[sc["audit.json"]])
            board = json.loads(raw[intake["normalized_sha256"]])
            assert len(board)==audit["games"]==intake["accepted_games"] and audit["date"]==day
            assert audit["frozen_day0_sha256"]==pins[DAY0] and audit["v15_artifact_sha256"]==pins[V15]
            schedule = schedules[day]
            missing = ""
            if day==sel.END:
                assert "gs_spec.json" not in sc and len(schedule)==8 and len(board)==7
                omitted, = [z for z in schedule if z["id"]==2026020560]
                assert (omitted["awayTeam"]["abbrev"],omitted["homeTeam"]["abbrev"])==("CHI","OTT")
                assert omitted["startTimeUTC"]<intake["ingested_utc"]<min(z["start_utc"] for z in board)
                missing = str(omitted["id"])
                schedule = [z for z in schedule if z["id"]!=omitted["id"]]
            items = verify_games(board,json.loads(raw[intake["raw_sha256"]]),day,schedule,
                                 records(raw[sc["day0_all.csv"]]),records(raw[sc["v15_all.csv"]]))
            gs = json.loads(raw[sc["gs_audit.json"]])
            assert gs["original_totals_cdf"]=="NOT_CERTIFIED"
            base = dict(date=day,run_id=run_id,receipt_sha256=h,edition=label)
            info = dict(**base,started_utc=a["started_utc"],path=path,games=len(items),raw_sha256=intake["raw_sha256"],
                        board_sha256=intake["normalized_sha256"],gs_audit_sha256=sc["gs_audit.json"],
                        scheduled=len(schedules[day]),omitted_game=missing,verified_quote_time="NO",eligibility="BLOCKED")
            if "gs_spec.json" not in sc:
                assert gs["status"]=="NOT_OFFERED_OR_NOT_SUPPLIED" and not r["sidecars"] and "grand_salami.csv" not in sc
                assert day==sel.END or (day=="2026-12-16" and label=="superseded")
                ledger.append(dict(**info,status=gs["status"]))
                continue
            spec_h,csv_h = sc["gs_spec.json"],sc["grand_salami.csv"]
            spec,rows = json.loads(raw[spec_h]),records(raw[csv_h])
            assert r["sidecars"]==[dict(name="gs.json",sha256=spec_h)] and gs["spec_sha256"]==spec_h
            assert gs["rows"]==6 and gs["status"]=="RESEARCH_ONLY" and gs["game_ids"]==spec["game_ids"]
            terms = match_contracts(spec,board,day)
            digest = sha256(raw[spec_h]+b"\0"+raw[csv_h]).hexdigest()
            old,expected,values = stored[day]
            if label=="superseded":
                assert day=="2026-12-17" and digest!=old
                status = "SUPERSEDED"
            else:
                assert digest==old and spec==expected and sel.rows_key(rows)==sel.rows_key(values)
                status = "DUPLICATE" if day in seen else "MATCH"
                if day in seen:
                    assert day=="2026-12-14" and seen[day]==(digest,items)
                seen[day] = (digest,items)
            mean = math.fsum(z["expected_goals"] for z in items)
            assert abs(mean-gs["expected_goals"])<1e-12
            dist = convolve(hist,[z["ml_bin"] for z in items])
            checked = check_rows(rows,terms,spec,dist,mean,min(z["official_start"] for z in items))
            ledger.append(dict(**info,status=status,gs_spec_sha256=spec_h,gs_csv_sha256=csv_h,
                               calculated_snapshot=digest,stored_snapshot=old,mean=mean,
                               offsets=sum(z["display_offset_seconds"]!=0 for z in items)))
            contracts.extend(dict(**base,status=status,**z) for z in checked)
            games.extend(dict(**base,status=status,**z) for z in items)
        assert seen.keys()==stored.keys() and len(seen)==4 and len(contracts)==36
        assert sum(r["status"]=="MATCH" for r in games)==28
        return added,[trained],ledger,games,contracts,transfers(raw,ledger,chain,prior)


if __name__=="__main__":
    for name,rows in zip(("sources","training","editions","games","contracts","transfer"),run(Path.home()),strict=True):
        write_once("v11_boards_"+name,csv_report(rows))
