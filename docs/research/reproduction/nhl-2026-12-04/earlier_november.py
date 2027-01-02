"""Earlier November retrospective only. No observation or release changes."""
from collections import Counter
from datetime import datetime as dt, timedelta
from io import BytesIO
import json
from pathlib import Path
import sys
from unittest.mock import patch
from zipfile import ZipFile

import direct_day0 as common
import league_srs_clock as clock
import nov12_delivery_identity as tw
import november_receipts as se
import nov22_parity as src
from count_forward import records, table
from november_linkage import pin, num, write_once

FOLDER = "NHL_EARLY_BOARD_20261229T124103Z"
RECEIPTS = "5cfd056e938014440c594d2e95ebbc8a122fad5e2288a9cd35d09c1a8470e63b"
MARKETS = {"Moneyline":"ML","Spread":"PL","Total":"OU"}
utc = dt.fromisoformat


def saved(text,name,sha):
    rows = records(text.encode())
    assert rows==common.saved(name+".csv",sha)
    return rows


def recover(root,data,dl):
    retry = dl/"BOVADA_FIVE_SPORT_NOV7_RETRY_QUOTE_AND_SCORING_SNAPSHOT.zip"
    seven = se.build(data,root,retry)
    old = saved(seven["games"],"november_receipts_games","374b6fa35b74abf6c32347ff4ac7fa83f73383f5b18590f8798ea9a67bc5e1b6")
    lookup = {r["event_id"]:r for r in old if r["batch"]==se.RETRY}
    sides = saved(seven["sides"],"november_receipts_sides","619c869d360b25f0c0c837225e5f03061ee3f6629c8e1130a740e16621a49257")
    with ZipFile(retry) as z:
        scores = [r for r in records(z.read("NHL_DAY0_ALL_SCORES.csv")) if r["model_role"]=="CHAMPION"]
    assert len(scores)==len(sides)==72
    for r in sides:
        e = r["event_id"]
        g = lookup[e]
        assert r["nhl_id"]==g["nhl_id"] and r["captured"]==g["capture"]
        hit, = [x for x in scores if x["game_id"]==e and x["market"]==MARKETS[r["market"]]
                and (x["selection"]==r["side"] if r["market"]=="Total" else
                 x["selection"].startswith(x["game"].split(" @ ")[int(r["side"]=="Home")]))]
        assert utc(hit["quote_captured_utc"])==utc(g["capture"]) and utc(hit["start_utc"])==utc(g["book_start"])
        assert hit["historical_controls_sha256"]==common.frozen.CONTROL
        yield "07",r,g["book_start"],g["capture"],hit,hit["model"],hit["model_p_win"],hit["american_odds"]
    twelve = saved(tw.report(data),"nov12_delivery_identity","272405f6ccd9ca91908d3129409dcff3061bacb942432e6a39aca83bcf3813ec")
    meta = json.loads((data/"captures"/tw.RUN/(tw.STEM+".meta.json")).read_bytes())
    quotes,archive = tw.fixture_rows()
    for r in twelve:
        key = r["event_id"],r["market"],r["side"]
        q,hit = quotes[key],archive[key+("CHAMPION",)]
        suffix = f" {float(q['line']):+g}" if r["market"]=="Spread" else ""
        assert q["description"]==hit["game"] and q["selection"]+suffix==hit["selection"]
        assert r["as_of"]==hit["quote_timestamp"] and r["received_utc"]==meta["received_utc"]
        assert r["response_sha256"]==meta["body_sha256"]
        r.update(american=q["odds_american"],line=q["line"],url=meta["url"],raw_sha256=r["response_sha256"],
                 captured=r["received_utc"])
        yield "12",r,r["start_utc"],r["as_of"],hit,hit["model_version"],hit["model_p"],hit["odds"]


def official(root,history,cutoffs):
    folder = root/FOLDER
    receipts = sorted(folder.glob("*.json"))
    assert len(receipts)==13  # 11 receipts plus two score bodies
    pin(b"".join(p.read_bytes() for p in receipts),RECEIPTS)
    finals,times = {},[]
    for week,prev,day in (("04","06","07"),("11","11","12")):
        schedule = json.loads((root/src.EARLY/("2026-11-"+week+".json")).read_bytes())
        by_day = {d["date"][-2:]:d["games"] for d in schedule["gameWeek"]}
        for g in by_day[prev]:
            gid = str(g["id"])
            local = g["venueUTCOffset"]
            # Only the three Alberta reports carry ABT. Use NHL's per-venue offset.
            if b"ABT" in (folder/(gid+".htm")).read_bytes():
                assert g["homeTeam"]["abbrev"] in ("CGY","EDM") and local=="-06:00"
            with patch.dict(clock.OFFSETS,{"ABT":int(local[:3])}):
                t = clock.end_report(folder,dict(game_id=gid,start_time_utc=g["startTimeUTC"]))
            assert utc(t["end_minute_utc"])+timedelta(minutes=1)<cutoffs[day]
            times.append(dict(day=day,venue_offset=local,cutoff=cutoffs[day].isoformat(),**t))
        rec = json.loads((folder/(day+".receipt.json")).read_bytes())
        date = "2026-11-"+day
        assert rec["url"]=="https://api-web.nhle.com/v1/score/"+date and rec["status"]==200
        results = json.loads(pin((folder/(day+".json")).read_bytes(),rec["sha256"]))["games"]
        expected = {g["id"]:g for g in by_day[day]}
        for g in results:
            sched = expected.pop(g["id"])
            assert g["startTimeUTC"]==sched["startTimeUTC"] and g["gameState"]=="OFF"
            a,h = g["awayTeam"],g["homeTeam"]
            assert (a["abbrev"],h["abbrev"])==(sched["awayTeam"]["abbrev"],sched["homeTeam"]["abbrev"])
            assert history[date,a["abbrev"],h["abbrev"]][:2]==(a["score"],h["score"])
            key = day,se.name(sched["awayTeam"])+" @ "+se.name(sched["homeTeam"])
            assert key not in finals
            finals[key] = g,rec
        assert not expected
    assert len(finals)==23 and len(times)==9
    return finals,times


def verify_side(q,hit,model,prob,odds,x):
    assert num(q["line"])==num(hit["line"]) and num(q["american"])==num(odds)
    assert model==x["release"] and MARKETS[q["market"]]==x["market"]
    side = q["side"]
    name = side if x["market"]=="OU" else hit["game"].split(" @ ")[int(side=="Home")]
    suffix = f" {float(q['line']):+g}" if x["market"]=="PL" else ""
    assert hit["selection"]==name+suffix
    first = side in ("Home","Over")
    win = (x["day0"] if first else 1-x["day0"])*(1-x["day0_push"])
    if "model_p_push" in hit:
        assert abs(float(hit["model_p_push"])-x["day0_push"])<1e-12
        assert abs(float(hit["model_p_loss"])-(1-win-x["day0_push"]))<1e-12
    error = abs(win-float(prob))
    assert error<1e-12,(hit["game"],model,win,prob)
    return error


def run(root,data,dl):
    if not __debug__:
        raise RuntimeError("Assertions required")
    scorer,params = common.release(data)
    pkg = pin((data/"nhl_inline/v11/NHL_BETSHEET_AUTHORITY_V11.zip").read_bytes(),common.bench.nov.V11)
    with ZipFile(BytesIO(pkg)) as v11:
        key = common.bench.nov.PREFIX+"NHL_2026-11-22_MODEL_REPLAY_AUDIT_PACKAGE.zip"
        with ZipFile(BytesIO(pin(v11.read(key),src.PACKAGE))) as z:
            history,_,binary,prior = src.evidence(root,z)
    archive = list(recover(root,data,dl))
    assert len({r[1]["quote_id"] for r in archive})==len(archive)==138
    cutoffs = {day:min(utc(r[3]) for r in archive if r[0]==day) for day in ("07","12")}
    finals,times = official(root,history,cutoffs)
    rows,sides,features = [],[],[]
    for event in sorted({r[1]["event_id"] for r in archive}):
        bundle = [r for r in archive if r[1]["event_id"]==event]
        (d,game,start,observed,asof), = {(d,h["game"],b,q["captured"],c) for d,q,b,c,h,*_ in bundle}
        final,rec = finals.pop((d,game))
        day = "2026-11-"+d
        assert cutoffs[d]==utc(asof)<=utc(observed)<utc(start)==utc(final["startTimeUTC"])
        a,h = final["awayTeam"]["abbrev"],final["homeTeam"]["abbrev"]
        gid = str(final["id"])
        by = {(r["market"],r["side"]):r for _,r,*_ in bundle}
        assert len(by)==len(bundle)==6 and all(q.get("nhl_id",gid)==gid for q in by.values())
        def values(team,side):
            ml,pl,ou = by["Moneyline",team],by["Spread",team],by["Total",side]
            assert num(ml["line"]) is None
            prices = [num(x["american"]) for x in (ml,pl,ou)]
            assert all(abs(p)>=100 and int(p)==p for p in prices)
            return dict(ml_price=int(prices[0]),pl_price=int(prices[1]),pl_line=float(pl["line"]),
                        total_price=int(prices[2]),total_line=float(ou["line"]))
        left,right = values("Away","Over"),values("Home","Under")
        assert left["pl_line"]==-right["pl_line"] and left["total_line"]==right["total_line"]
        line = left["total_line"]
        past = {k:v for k,v in history.items() if k[0]<day}
        v = src.vector(past,day,a,h,prior,line,(left["total_price"],right["total_price"]))
        mu = src.reconstruct(binary,v)
        o,u,push = src.probabilities(mu,line)
        features.append(dict(nhl_id=gid,date=day,history_through=max(k[0] for k in past),history_games=len(past),
                             **dict(zip(src.FEATURES,v,strict=True)),mu=mu))
        g = dict(game_id=event,away=a,home=h,start_utc=start,quote_away=left,quote_home=right)
        r = dict(date=day,game=a+"@"+h,nhl_id=gid,event_id=event,observed=observed,
                 official_start=final["startTimeUTC"],final_total=sum(history[day,a,h][:2]),line=line,
                 market_over=v[-1],p_over=o,p_push=push,p_under=u,conditional_over=o/(1-push))
        results = common.matched(g,r,final,scorer,params)
        for x in results:
            x.update(final_url=rec["url"],final_received=rec["received"],final_sha256=rec["sha256"])
        rows.extend(results)
        for _,q,_,_,hit,model,prob,odds in bundle:
            x, = [x for x in results if x["market"]==MARKETS[q["market"]]]
            err = verify_side(q,hit,model,prob,odds,x)
            sides.append(dict(nhl_id=gid,as_of=asof,book_start=start,
                    **{k:q[k] for k in ("event_id","quote_id","market","side","line","american","market_id",
                                       "outcome_id","price_id","captured","url","raw_sha256")},
                    day0_saved_win=prob,absolute_error=err,forecast_issuance="UNVERIFIED"))
    assert not finals and Counter(x["market"] for x in rows)==dict(ML=23,PL=23,OU=23)
    metrics = common.evaluate(rows)
    assert len(metrics)==28
    for key,output in (("games",rows),("metrics",metrics),("sides",sides),("history",times),("features",features)):
        write_once("earlier_november_"+key,table(output))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
