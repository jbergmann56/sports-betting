"""Reconcile frozen V15 parity, official history and separately timed November evidence."""
from collections import Counter, defaultdict
from datetime import datetime as dt, timezone
from io import BytesIO
import json
from pathlib import Path
import sqlite3
import sys
from zipfile import ZipFile

import numpy as np

import count_v6_training as training
from count_forward import records, table
from league_srs_clock import fit
from november_day0 import HERE, DAY0, CONTROL, inputs, frozen
from november_linkage import pin, num, write_once
from november_receipts import name, RECEIPTS
from october_cohort import COUNT, freeze, digest
from oct28_seasonal import check_history
from structural_totals_replay import SCHEDULE

LATE = "NHL_LATE_NOVEMBER_20261229T114951Z"
EARLY = "NHL_NOVEMBER_LINEAGE_20261229T112650Z"
PRIVATE = "6b01eebfde94bfe1051fe21b29edd9f20344e904e91cea684c9d578742c6982a"
PACKAGE = "b68f1f86125e806106d4c195403f3f299921cd77364293cc49f62f6e51dfbb31"
REGISTRY = "756b35ca50ae1f26d993eb57f374445c4f97f035f693e0f6b3a9f48bcf417e84"
DISPLAY = "4724d24bef02367998d0826d7ad3000f3a5e0a7c9bf5b83073885f3e3d3499f0"
DATE = "2026-11-22"
from datetime import date
from statistics import mean
from oct28_seasonal import FEATURES,reconstruct,probabilities
from day0_price_lineage import router
def state(history,day,team):
    rows = []
    for (d,a,h),(x,y,_) in sorted(history.items()):
        if d<day and team in (a,h):
            rows.append((d,x,y) if team==a else (d,y,x))
    assert len(rows)>=10 and len(set(d for d,_,_ in rows))==len(rows)
    prev = rows[-1][0]
    rest = (date.fromisoformat(day)-date.fromisoformat(prev)).days
    assert rest>0
    out = dict(games_before=len(rows),days_since_game=rest,back_to_back=int(rest==1),history_through=prev)
    for n in (5,10):
        for i,k in ((1,"gf"),(2,"ga")):
            out[k+"_last"+str(n)] = mean(row[i] for row in rows[-n:])
    return out


def vector(history,day,away,home,prior,line,prices):
    a,h = [state(history,day,t) for t in (away,home)]
    def env(n):
        return sum(r[k+"_last"+str(n)] for r in (h,a) for k in ("gf","ga"))/2
    week = 1+(date.fromisoformat(day)-date(2026,9,29)).days//7
    market = router()["no_vig"](*prices)[0]
    return [env(10),env(5)-env(10),(h["gf_last10"]+a["ga_last10"])/2,(a["gf_last10"]+h["ga_last10"])/2,
            prior[home]+prior[away],abs(prior[home]-prior[away]),h["days_since_game"]-a["days_since_game"],
            h["back_to_back"]+a["back_to_back"],int(week<=7),0,line,market]


def evidence(root,z):
    files,*_ = freeze(root)
    hist,_ = check_history(root,files)
    early,late = root/EARLY,root/LATE
    receipts = json.loads(pin((early/"receipts.json").read_bytes(),RECEIPTS))
    receipts["2026-11-18"] = json.loads(pin((late/"receipt.json").read_bytes(),
        "ff706cbab779b748d4ad1ccb0b052df5afb40ed703abace2de5e77bc2909f921"))
    history = {(r["date"],r["away"],r["home"]):(int(r["away_goals"]),int(r["home_goals"]),r["outcome"]) for r in hist}
    games = {}
    for day,meta in receipts.items():
        assert meta["url"]=="https://api-web.nhle.com/v1/schedule/"+day and meta["status"]==200
        raw = pin(((late if day=="2026-11-18" else early)/(day+".json")).read_bytes(),meta["sha256"])
        for d in json.loads(raw)["gameWeek"]:
            for g in d["games"]:
                assert g["gameType"]==2 and g["gameState"]=="OFF"
                a,h = g["awayTeam"],g["homeTeam"]
                key = (d["date"],a["abbrev"],h["abbrev"])
                if d["date"]<DATE:
                    assert key not in history
                    history[key] = (a["score"],h["score"],g["gameOutcome"]["lastPeriodType"])
                if d["date"] in ("2026-11-21",DATE,"2026-11-24"):
                    matchup = name(a)+" @ "+name(h)
                    assert matchup not in games
                    games[matchup] = dict(date=d["date"],away=a["abbrev"],home=h["abbrev"],
                                          nhl_id=g["id"],official_start=g["startTimeUTC"])
    assert len(games)==len({g["nhl_id"] for g in games.values()})==20
    stage = records(z.read("NHL_2026_27_RESULTS_STAGING_372_THROUGH_NOV21.csv"))
    assert len(history)==len(stage)==372
    assert history=={(r["date"],r["away"],r["home"]):(int(r["away_goals"]),int(r["home_goals"]),r["outcome"]) for r in stage}
    manual = [r for r in stage if "2026-10-29"<=r["date"]<="2026-11-18"]
    assert len(manual)==144 and all("playerwon.ca" in r["source"] for r in manual)
    assert sum(d<"2026-11-06" for d,_,_ in history)==261
    assert sum(d<"2026-11-19" for d,_,_ in history)==346
    report = root/"GAMBLING_PROJECT_SETTINGS_EXPORT_20261128/source_texts/15_NHL_PHASE1_2_EXECUTION_REPORT_20261119.md"
    pin(report.read_bytes(),"ea49b49e55bd78cce3def39cf163d29665fc40f88e19794aac57cde44cf6d0d7")
    with ZipFile(root.parent/training.AUTH) as outer:
        data = pin(outer.read(training.PREFIX+"NHL_original_V15_daily_scorer.zip"),training.V15)
    with ZipFile(BytesIO(data)) as original:
        pin(original.read("v15_frozen/score_next_slate.py"),"9068f17e2248aa5d658a8b2fef9beb33bf4645bdccf3aee5665d27908bd8d2ff")
        binary = pin(original.read("v15_frozen/V15_CONDITIONAL_COUNT_V6.joblib"),COUNT)
        priors = original.read("v15_frozen/PRIOR_SRS_FROZEN.csv")
    assert binary==files["V15_CONDITIONAL_COUNT_V6.joblib"]==z.read("frozen/NHL_OU_CONDITIONAL_COUNT_V6.joblib")
    assert priors==files["PRIOR_SRS_FROZEN.csv"]==z.read("frozen/PRIOR_SRS_FROZEN.csv")
    prior = {r["team_abbr"]:float(r["srs"]) for r in records(priors)}
    assert len(prior)==32
    return history,games,binary,prior


def clocks(root,games):
    path = root.parent/"bovada_history.sqlite"
    pin(path.read_bytes(),PRIVATE)
    db = sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)
    db.row_factory = sqlite3.Row
    try:
        snaps = list(db.execute("SELECT * FROM snapshots ORDER BY captured_at"))
        scores = list(db.execute("SELECT * FROM scores WHERE json_extract(payload,'$.sport')='NHL'"))
    finally:
        db.close()
    assert len(snaps)==6 and len(scores)==240
    pairs = defaultdict(list)
    for r in scores:
        p = json.loads(r["payload"])
        assert r["start"]==p["start"] and r["contract"]==p["contract"]
        assert json.loads(r["model"])==[p["role"],p["version"]]
        assert p["status"]=="unscored" and p["reason"]=="model_artifact_unavailable"
        assert all(p[k] is None for k in ("p_win","p_push","ev","tier"))
        pairs[r["snapshot_id"],p["outcome_id"]].append(p)
    ledger = []
    for snap in snaps:
        cap = json.loads(pin(snap["capture"].encode(),snap["capture_hash"]))
        reg = json.loads(pin(snap["registry"].encode(),REGISTRY))
        assert snap["registry_hash"]==REGISTRY and reg["revision"]=="2026-11-17.audit.1"
        assert reg["status"]=="chat_evidence_only" and cap["captured_at"]==snap["captured_at"]
        feed = cap["feeds"]["NHL"]
        if "payload" not in feed:
            assert feed.get("not_captured") or "rejected_payload" in feed
            continue
        assert feed["url"]=="https://www.bovada.lv/services/sports/event/v2/events/A/description/hockey/nhl"
        block, = feed["payload"]
        for e in block["events"]:
            g = games[e["description"]]
            start = dt.fromtimestamp(e["startTime"]/1000,timezone.utc)
            official = dt.fromisoformat(g["official_start"])
            assert (start-official).total_seconds() in (0,600)
            assert dt.fromisoformat(feed["observed_at"])<=dt.fromisoformat(cap["captured_at"])<min(start,official)
            assert e["type"]=="GAMEEVENT" and e["sport"]=="HCKY" and not e["live"] and e["status"]=="U"
            teams = {t["home"]:t["name"] for t in e["competitors"]}
            assert e["description"]==teams[False]+" @ "+teams[True]
            lines, = [x for x in e["displayGroups"] if x["description"]=="Game Lines" and x["defaultType"] and not x["alternateType"]]
            for m in lines["markets"]:
                period = m["period"]
                if not period["main"] or period["live"] or period["description"]!="Game":
                    continue
                market = {"2W-12":"ML","2W-HCAP":"PL","2W-OU":"OU"}[m["key"]]
                assert m["status"]=="O" and len(m["outcomes"])==2
                for o in m["outcomes"]:
                    assert o["status"]=="O"
                    code = o["type"]
                    side = {"A":g["away"],"H":g["home"],"O":"Over","U":"Under"}[code]
                    assert o["description"]==(side if market=="OU" else teams[code=="H"])
                    price = o["price"]
                    both = pairs.pop((snap["id"],o["id"]))
                    assert len(both)==2 and {(p["role"],p["version"]) for p in both}=={("champion","Day-0"),("challenger","V15")}
                    for p in both:
                        assert p["event"]==e["description"] and p["market"]==m["description"] and p["main_game_lines"]
                        assert p["period"]=="Game" and p["selection"]==o["description"] and not p["live"]
                        assert p["observed_at"]==feed["observed_at"] and dt.fromisoformat(p["start"])==start
                        assert p["provider_last_modified"]==e["lastModified"]
                        assert json.loads(p["contract"])==["NHL",e["id"],m["id"],o["id"],p["line"]]
                        assert num(p["line"])==num(price.get("handicap")) and p["american"]==num(price["american"])
                    ledger.append(dict(**g,observed=feed["observed_at"],saved=cap["captured_at"],book_start=start.isoformat(),
                        event_id=e["id"],market=market,side=side,line=price.get("handicap"),american=int(num(price["american"])),
                        market_id=m["id"],outcome_id=o["id"],price_id=price["id"],url=feed["url"],
                        capture_sha256=snap["capture_hash"],stored_scores="UNSCORED",enrollment="BLOCKED"))
    assert not pairs and len(ledger)==120
    for k,n in (("nhl_id",20),("event_id",20),("market_id",60),("outcome_id",120),("price_id",120)):
        assert len({r[k] for r in ledger if r[k]})==n
    assert all(len({(r["market"],r["side"]) for r in ledger if r["nhl_id"]==g["nhl_id"]})==6 for g in games.values())
    return ledger


def messages(root):
    items = json.loads(pin((root/LATE/"messages.json").read_bytes(),DISPLAY))
    assert len(items)==5
    text = [m["text"].replace("\u2212","-").replace("\u2013","-").replace("\\","").replace("*","") for m in items]
    assert "NHL_2026-11-22_MODEL_REPLAY_AUDIT_PACKAGE.zip" in text[3]
    assert "Archived V15 forecast parity" in text[4]
    assert items[0]["ended"]<items[1]["ended"]<"2026-11-06T21:57"
    assert items[2]["ended"]<"2026-11-22T13:20"<items[3]["ended"]<"2026-11-22T17:30"
    return text


def morning(history,binary,prior,text):
    late = records(pin((HERE/"november_day0_nov6.csv").read_bytes().replace(b"\r\n",b"\n"),
        "b628be5b6ebf9c3d27bc8ab83fb2897e679caa4043ee3752cd81b658834855a6"))
    ids = records(pin((HERE/"november_receipts_games.csv").read_bytes().replace(b"\r\n",b"\n"),
        "374b6fa35b74abf6c32347ff4ac7fa83f73383f5b18590f8798ea9a67bc5e1b6"))
    day = "2026-11-06"
    rows = []
    for game,label in [("CBJ-BUF","Columbus-Buffalo"),("ANA-CGY","Anaheim-Calgary"),("SJS-MIN","San Jose-Minnesota")]:
        away,home = game.split("-")
        part1 = text[0].split("| "+away+" @ "+home+" | ML |")[1].split("Under 6.5 |")[0]
        part2 = text[1].split("| "+label.replace("-"," @ ")+" |")[1]
        def readprice(s):
            return int(num(s.split("|")[0].strip()))
        over = readprice(part1.split("Over 6.5 |")[1])
        under = readprice(text[0].split("| "+away+" @ "+home+" | ML |")[1].split("Under 6.5 |")[1])
        assert (over,under)==tuple(readprice(part2.split(side+" 6.5 |")[1]) for side in ("Over","Under"))
        mu,p = text[1].split("| "+label+" Under 6.5 |")[1].split("|")[:2]
        reported = float(p.strip().rstrip("%"))/100
        gid, = [r["nhl_id"] for r in ids if r["matchup"]==game and r["date"]==day]
        afternoon = {r["side"]:int(float(r["american"])) for r in late if r["nhl_id"]==gid and r["market"]=="Total" and float(r["line"])==6.5}
        vectors = []
        for clock,pair in (("MORNING_DISPLAY",(over,under)),("AFTERNOON_CONTROL",(afternoon["Over"],afternoon["Under"]))):
            v = vector(history,day,away,home,prior,6.5,pair)
            vectors.append(v)
            rate = reconstruct(binary,v)
            _,prob,push = probabilities(rate,6.5)
            assert push==0
            match = f"{prob*100:.2f}%"==p.strip()
            assert match==(clock=="MORNING_DISPLAY")
            if match:
                assert f"{rate:.2f}"==mu.strip()
            rows.append(dict(nhl_id=gid,game=game,clock=clock,over=pair[0],under=pair[1],**dict(zip(FEATURES,v)),
                projected=rate,displayed_goals=mu.strip(),p_under=prob,displayed_p=reported,
                delta_points=(prob-reported)*100,display_match=int(match),issuance="UNVERIFIED"))
        assert vectors[0][:-1]==vectors[1][:-1] and vectors[0][-1]!=vectors[1][-1]
    return rows


def ratings(downloads,history,z):
    path = downloads/"NHL_MODEL_CURRENT_AUTHORITATIVE.zip"
    with ZipFile(BytesIO(pin(path.read_bytes(),"4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255"))) as package:
        for k in ("model_nhl.py","segment_nhl.py"):
            assert z.read("frozen/"+k)==package.read("nhl_validation/"+k)
        model = digest(package.read("outputs/nhl_segments_2025/nhl_segment_champion_challengers.pkl"))
        assert all(r["model_package_sha256"]==model and r["authorization"]=="NOT_AUTHORIZED" for r in
                   records(z.read("NHL_NOV22_FROZEN_WEEK8_STRUCTURAL_RESEARCH_ALL_CONTRACTS.csv")))
        past = [g for g in json.loads(package.read(SCHEDULE)) if g["season"]==2026 and g["game_type"]=="R" and g["game_state"] in ("OFF","FINAL")]
    assert len(past)==1312
    teams = sorted({t for _,a,h in history for t in (a,h)})
    def row(a,h,x,y):
        return dict(away_abbr=a,home_abbr=h,away_goals=x,home_goals=y)
    old = fit([row(g["away_team_abbr"],g["home_team_abbr"],g["away_score"],g["home_score"]) for g in past],teams)
    def current(day):
        data = [row(a,h,x,y) for (d,a,h),(x,y,_) in history.items() if d<day]
        return fit(data,teams,np.array([old[t] for t in teams]))
    now = current(DATE)
    prev = current(max(d for d,_,_ in history if d<="2026-11-15"))
    return old,now,prev


def verify_replay(history,binary,prior,z,downloads,text,quotes):
    rt,ct,*_ = inputs()
    score,params = frozen(rt,ct,"accurate")
    par = json.loads(z.read("frozen/FROZEN_DAY0_SEGMENT_PARAMETERS.json"))
    assert par["controls_sha256"]==CONTROL and par["coefficients"]==params and par["max_training_season_end"]==2025
    assert digest(z.read("frozen/FROZEN_day0_production.py"))==DAY0==par["implementation_sha256"]
    board = json.loads(z.read("NHL_NOV22_PRICE_BOARD.json"))
    day0,checks = score(board,params)
    saved = records(z.read("NHL_NOV22_DAY0_FROZEN_ALL_168_ROWS.csv"))
    assert len(board)==5 and len(day0)==len(saved)==60
    for a,b in zip(day0,saved,strict=True):
        assert b["source_label"]=="BetUS direct page" and b["evidence"]=="BOVADA_PUBLIC_PAGE_UNTIMESTAMPED"
        assert b["date"]==DATE and float(b["authorized_stake_usd"])==a["authorized_stake_usd"]==0
        assert all(str(v if v is not None else "")==b[k] for k,v in a.items() if k not in ("date","authorized_stake_usd"))
    old,now,prev = ratings(downloads,history,z)
    week = records(z.read("NHL_NOV22_WEEK8_FEATURES_ASOF_NOV21.csv"))
    original = records(z.read("NHL_NOV22_V15_FEATURES.csv"))
    totals = records(z.read("NHL_NOV22_V15_REPLAY_28_TOTAL_SIDES.csv"))
    assert len(week)==len(original)==5 and len(totals)==10
    prices = records(z.read("NHL_NOV22_ALL_30_MARKET_SIDES.csv"))
    assert len(prices)==30
    cross,features = [],[]
    for g in board:
        a,h = g["away"],g["home"]
        key = g["game_id"]
        assert key=="NHL:"+DATE+":"+a+"@"+h
        left,right = g["quote_away"],g["quote_home"]
        line = left["total_line"]
        assert line==right["total_line"]
        match = a+" @ "+h
        assert f"Moneyline {a} {left['ml_price']:+d} / {h} {right['ml_price']:+d}" in text[2]
        part = text[2].split(match)[-1].split("---")[0]
        assert f"Total {line:.1f} (Over {left['total_price']:+d} / Under {right['total_price']:+d})" in part
        q = [r for r in quotes if r["date"]==DATE and (r["away"],r["home"])==(a,h)]
        assert len(q)==6 and g["start_utc"]==q[0]["official_start"] and str(g["event_id"])!=q[0]["event_id"]
        for r in q:
            m,s = r["market"],r["side"]
            item, = [t for t in prices if t["game_id"]==key and t["market"]==m and t["selection"].split()[0]==s]
            assert item["provenance"]==("NHLSHARPS_REFERENCE_NOT_BOVADA" if m=="PL" else "BOVADA_IN_CHAT_PREVIOUS_NOV22_SNAPSHOT")
            archived, = [t for t in saved if t["game_id"]==key and t["market"]==m and t["selection"]==item["selection"] and t["model_role"]=="CHAMPION"]
            assert num(archived["american_odds"])==num(item["odds"]) and num(archived["line"])==num(item["line"])
            same = num(item["odds"])==num(r["american"]) and num(item["line"])==num(r["line"])
            cross.append(dict(nhl_id=r["nhl_id"],matchup=match,market=m,side=s,source=item["provenance"],
                package_line=item["line"],package_price=item["odds"],observed_line=r["line"],observed_price=r["american"],
                outcome_id=r["outcome_id"],terms_equal=int(same),receipt_link="UNVERIFIED"))
        wr, = [r for r in week if (r["away"],r["home"])==(a,h)]
        assert wr["feature_cutoff_exclusive"]==DATE and wr["analysis_week"]=="8"
        for side,team in (("away",a),("home",h)):
            state_values = state(history,DATE,team)
            assert state_values.pop("history_through")==wr[side+"_history_through"]
            state_values.update(prior_season_srs=old[team],pregame_srs=now[team],srs_slope_7d=now[team]-prev[team])
            assert all(abs(float(wr[side+"_"+k])-v)<1e-10 for k,v in state_values.items())
        v = vector(history,DATE,a,h,prior,line,(left["total_price"],right["total_price"]))
        ref, = [r for r in original if r["game"]==key]
        diff = max(abs(float(ref[k])-x) for k,x in zip(FEATURES,v,strict=True))
        assert diff<1e-12
        mu = reconstruct(binary,v)
        over,under,push = probabilities(mu,line)
        errors = []
        for label,p in (("Over",over),("Under",under)):
            row, = [r for r in totals if r["game_id"]==key and r["selection"]==label]
            assert row["model_version"]=="NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"
            assert num(row["line"])==num(line) and num(row["american_odds"])==num((left if label=="Over" else right)["total_price"])
            errors.extend(abs(float(row[k])-x) for k,x in (("expected_goals",mu),("model_p_win",p),
                          ("model_p_loss",1-p-push),("model_p_push",push)))
        assert max(errors)<1e-12
        features.append(dict(nhl_id=q[0]["nhl_id"],matchup=match,**dict(zip(FEATURES,v)),feature_error=diff,
            replay_error=max(errors),day0_rows=12,week8_teams=2,v15_sides=2,issuance="UNVERIFIED"))
    return cross,features


def scan(root,z):
    names = [n for n in z.namelist() if n.endswith((".csv",".py",".json",".md",".txt"))]
    assert len(names)==27
    texts = [z.read(n).lower() for n in names]+[(root/LATE/"messages.json").read_bytes().lower()]
    for term in (b"pl_early_composite",b"ou_late_over_consensus",b"segment_router",b"v0.1",b"v0_1"):
        if any(term in raw for raw in texts):
            raise ValueError("Review registry candidate before drawing any conclusion")


def run(root,downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    with ZipFile(BytesIO(pin((downloads/"NHL_2026-11-22_MODEL_REPLAY_AUDIT_PACKAGE.zip").read_bytes(),PACKAGE))) as z:
        scan(root,z)
        history,games,binary,prior = evidence(root,z)
        text = messages(root)
        quotes = clocks(root,games)
        first = morning(history,binary,prior,text)
        cross,features = verify_replay(history,binary,prior,z,downloads,text,quotes)
        for key,rows in (("clocks",quotes),("morning",first),("comparison",cross),("features",features)):
            write_once("nov22_"+key,table(rows))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
