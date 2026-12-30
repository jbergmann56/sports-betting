"""Verify December 30 native export and delivered ledger without reading target outcomes."""
from datetime import datetime
import json
from pathlib import Path
import sys

from count_forward import records,table
from dec29_native import D0,V15,W8,S,vector
from direct_day0 import saved
from november_linkage import num,pin,write_once

DAY = "2026-12-30"
ROOT = "NHL_DEC30_PAIR_FREEZE_20261230T064313Z"
MANIFEST = "d98f68d8d2dd49db42c21469bb7a9af053c915b42db09e2d4dfdd320bd0fefbc"
DELIVERY = "316c76edc22f927e4ee8e0e02893ef30fbcdf5722461f8f2be3068c20f66ed01"
LAST = "2026-12-30T06:43:26.176617+00:00"
utc = datetime.fromisoformat


def score(models,game,b,quotes,version):
    rows = {}
    for side,q in quotes.items():
        x, = [r for r in models["all_scored"] if r["game"]==game and r["market"]=="OU"
              and r["selection"]==side and r["forecast_version"]==version]
        assert x["start_utc"]==b["start_utc"] and num(x["authorized_stake_usd"])==0
        assert num(x["line"])==num(q["line"]) and num(x["american_odds"])==num(q["odds_american"])
        if version==W8:
            r, = [r for r in models["week8_all"] if r["event_id"]==b["event_id"] and r["family"]=="OU"
                  and r["selection"]==side and r["model"]==W8]
            assert r["feature_cutoff_exclusive"]==DAY and r["feature_asof"]<DAY and r["date"]==DAY
            assert r["matchup"]==game and num(r["handicap"])==num(x["line"])
            assert r["model_package_sha256"]=="88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0"
            vec = r["probability_win"],r["probability_push"],r["probability_lose"]
        else:
            r, = [r for r in models["day0_all" if version==D0 else "v15_all"] if r["game_id"]==b["game_id"]
                  and r["market"]=="OU" and r["selection"]==side and r["model_version"]==version]
            assert r["date"]==DAY and r["game"]==game and num(r["line"])==num(x["line"])
            assert num(r["authorized_stake_usd"])==0
            vec = r["model_p_win"],r["model_p_push"],r["model_p_loss"]
        assert num(r["american_odds"])==num(x["american_odds"])
        assert abs(float(vec[0])-float(x["p_win"]))<1e-10 and abs(float(vec[1])-float(x["p_push"]))<1e-10
        rows[side] = vec
    return vector(rows,quotes["Over"]["line"])


def reconcile(original,delivery):
    def key(r):
        return tuple(r[k] for k in ("game","market","selection","forecast_version"))
    assert len(set(map(key,original)))==len(original)==len(delivery)>0
    for x,y in zip(sorted(original,key=key),sorted(delivery,key=key)):
        assert all(x[k]==y[k] for k in x)


def quotes(b):
    o,u = b["quote_away"],b["quote_home"]
    assert (o["total_side"],u["total_side"])==("O","U")
    assert o["total_line"]==u["total_line"] and o["total_line"]>0
    return {side:dict(line=q["total_line"],odds_american=q["total_price"]) for side,q in
            (("Over",o),("Under",u))}


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    folder = root/ROOT
    sources = json.loads(pin((folder/"received.json").read_bytes(),MANIFEST))
    sources.append(dict(path="delivery.csv",received=LAST,sha256=DELIVERY,size=37477))
    info = {r["path"]:r for r in sources}
    assert len(info)==len({r["received"] for r in sources})==17
    files = {k:pin((folder/k).read_bytes(),r["sha256"]) for k,r in info.items()}
    assert all(len(files[k])==r["size"] for k,r in info.items())
    def doc(k):
        return json.loads(files[k+".json"])
    daily = doc("native/daily_receipt")
    paste = doc("paste_run_receipt")
    board = doc("board/80855113fb35a5da/receipt")
    assert board["ledger_sha256"]==daily["outputs"]["all_scored_with_pnl.csv"]==DELIVERY
    assert daily["status"]==paste["status"]=="COMPLETE_OFFLINE_RESEARCH"
    assert board["slate_date"]==daily["date"]==paste["date"]==DAY
    assert paste["quote_status"]=="USER_PASTED_UNAUTHENTICATED" and daily["intake"]["observed_utc"] is None
    assert daily["frozen_assets_verified"]==8 and not daily["mutates_authority"]
    assert info[S+"audit.json"]["sha256"]==daily["outputs"]["audit.json"]
    assert info["native/intake/board.json"]["sha256"]==daily["intake"]["normalized_sha256"]
    for name,key in (("schedule","schedule"),("official_raw","official_schedule_raw"),("board","board")):
        assert info["paste_intake/"+name+".json"]["sha256"]==paste[key+"_sha256"]
    assert paste["board_sha256"]==daily["intake"]["raw_sha256"]
    assert utc(daily["started_utc"])<utc(board["created_utc"])<min(utc(x["received"]) for x in sources)
    state = doc("native/run/asof/state_receipt")
    dates = [x["date"] for x in records(files["native/run/asof/results.csv"])]
    assert state["cutoff_exclusive"]==DAY and len(dates)==state["games"]==636 and max(dates)=="2026-12-29"
    previous = saved("dec30_slate_enrollment_20261230T064216Z.csv",
                     "c0bc2b97445416448b9a1d09f2d8875a3b07751e700cd9b92c40c2fcbcfa5f63")
    eligible = {r["game_id"]:r for r in saved("prospective_totals_dec22_jan17_schedule.csv",
        "5f1bb0af81bcecdbfa7eb1865751c83fcfd30771b81410bf8828721e99dfa082") if r["league_date"]==DAY}
    current = json.loads(pin((root/"NHL_WINDOW_CHECK_20261230T064216Z/score.json").read_bytes(),
        "39b301a23bfa558b5f5111398594e6ab9fc2549460c437d9d70d1d0e1f2b9d64"))["games"]
    intake = doc("native/intake/board")
    models = {n:records(files[S+n+".csv"]) for n in ("day0_all","week8_all","v15_all","all_scored",
                                                      "v15_features","pregame_features")}
    assert list(map(len,models.values()))==[60,90,10,90,5,5]
    reconcile(models["all_scored"],records(files["delivery.csv"]))
    ledger,watch = [],[]
    assert len(previous)==len(current)==len(eligible)==len(intake)==5
    for r in previous:
        gid = r["id"]
        a,h,start = r["away"],r["home"],r["start_utc"]
        assert (a,h,start)==tuple(eligible[gid][k] for k in ("away","home","scheduled_start_utc"))
        assert utc(r["last_check"])<utc(LAST)<utc(start) and r["state"]=="FUT"
        for slate in (current,doc("paste_intake/official_raw")["games"]):
            g, = [x for x in slate if str(x["id"])==gid]
            assert (a,h,start)==(g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["startTimeUTC"])
            assert g["gameState"]=="FUT" and g["gameType"]==2 and g["gameScheduleState"]=="OK"
        b, = [x for x in intake if (x["away"],x["home"],x["start_utc"])==(a,h,start)]
        assert b["game_id"]==b["event_id"]=="NHL:"+DAY+":"+a+"@"+h
        q = quotes(b)
        line = q["Over"]["line"]
        f, = [x for x in models["pregame_features"] if x["event_id"]==b["event_id"]]
        v, = [x for x in models["v15_features"] if x["game"]==b["game_id"]]
        assert f["date"]==f["feature_cutoff_exclusive"]==DAY and (f["away"],f["home"])==(a,h)
        assert not f["away_goals"] and not f["home_goals"] and not f["outcome"]
        assert num(v["market_total_line"])==num(f["total_line"])==num(line)
        assert all("2026-09-01"<=f[t+"_history_through"]<DAY for t in ("away","home"))
        row = dict(id=gid,date=DAY,away=a,home=h,start_utc=start,local_event=b["event_id"],line=line,
                   run="NHL_20261230_0024/scored",revision=board["revision"],delivery_sha256=DELIVERY,
                   delivery_received=LAST,manifest=MANIFEST,quote=paste["quote_status"],book_receipt="UNKNOWN",
                   cutoff=DAY,away_through=f["away_history_through"],home_through=f["home_history_through"],
                   settlement="FULL_GAME_INCLUDING_OT_SO_VERIFY_AT_CLOSE",actual_start="PENDING",
                   authorization="RESEARCH_ONLY")
        for key,version in (("day0",D0),("v15",V15),("week8",W8)):
            meta = info[S+key+"_all.csv"]
            row[key+"_release"] = version
            row[key+"_received"],row[key+"_sha256"] = meta["received"],meta["sha256"]
            row[key+"_over"],row[key+"_push"],row[key+"_under"] = score(models,a+" @ "+h,b,q,version)
        ledger.append(row)
        watch.append(dict(r,last_check=LAST,last_pregame_check=LAST,status="FROZEN_PAIR_PENDING_ACTUAL_START"))
    assert len({x["id"] for x in ledger})==5
    return {"dec30_export_pairs":ledger,"dec30_export_sources":sources,
            "dec30_slate_enrollment_20261230T064326Z":watch}


if __name__=="__main__":
    for name,rows in run(Path(sys.argv[1])).items():
        write_once(name,table(rows))
