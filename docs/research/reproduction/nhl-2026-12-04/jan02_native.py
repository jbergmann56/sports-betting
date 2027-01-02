"""Preserve native Jan 2 research forecasts from the read-only NHL run catalog. No result grading."""
from collections import Counter
from datetime import datetime as dt, timezone
import json
from dec29_native import market, vector
from pathlib import Path
import sqlite3
import sys

from count_forward import records,table
from direct_day0 import saved
from november_linkage import num,pin,write_once

RUN = "NHL_V11_RESEARCH_2027-01-02_ce1b60f629d4"
DAY = "2027-01-02"
CHECK = "20270102T155837Z"
PIN = "f61588afca7c683416c092bd8b9db58f5464dad9a44d51bc7fe09f29a9af8c0d"
RAW = "f537a63b5f655e887e8079abbbc0ffd2becdf59f940d64fbffaf4d271d80db2c"
META = "a6c879a1b36dd8b8363a304effc1a259b1797478f590bfa29404534652165cdf"
LIVE = "bc5d1715cae827be021e73e67669b6e64f14f239e30f96ea913457497b06185a"
READS = "a291545fe4eb0e056aa97051c56205c356ffe1635eedb645dcdf9a9bd4ad0501"
D0 = "NHL-OU-DAY0-V1-2026-10-25"
V15 = "NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"
W8 = "Legacy SegmentChampion (research)"
S = "native/run/scored/"
utc = dt.fromisoformat


def fetch(data):
    db = sqlite3.connect((data/"gambling.sqlite").resolve().as_uri()+"?mode=ro",uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute("BEGIN")
        run, = db.execute("SELECT * FROM md_model_runs WHERE run_id=? AND sport='NHL'",(RUN,))
        assert run["run_kind"]=="RESEARCH"
        release, = db.execute("SELECT release_id FROM md_run_releases WHERE run_id=?",(RUN,))
        assert release[0]=="NHL_V11_BETSHEET_AUTHORITY_20261128"
        catalog = {x["stage_path"]:dict(x) for x in db.execute(
            "SELECT i.stage_path,f.sha256,f.bytes,f.registered_utc FROM md_run_inputs i "
            "JOIN md_source_files f ON i.source_sha256=f.sha256 WHERE i.run_id=?",(RUN,))}
        assert len(catalog)==44
        def source(path):
            meta = catalog[path]
            chunks = db.execute("SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no",(meta["sha256"],))
            b = pin(b"".join(r[0] for r in chunks),meta["sha256"])
            assert len(b)==meta["bytes"]
            return b
        manifest = json.loads(pin(source("PIN_MANIFEST.json"),PIN))
        assert manifest["run_id"]==RUN and manifest["release_id"]==release[0] and manifest["run_date"]==DAY
        assert len(manifest["files"])==43
        for r in manifest["files"]:
            assert all(r[k]==catalog[r["path"]][k] for k in ("bytes","sha256"))
        names = ["paste_intake/"+x+".json" for x in ("capture_evidence","schedule","official_raw","board")]
        names += ["native/intake/board.json","native/daily_receipt.json","paste_run_receipt.json",
                  "native/run/asof/state_receipt.json","native/run/asof/results.csv",S+"audit.json"]
        names += [S+x+".csv" for x in ("day0_all","v15_all","week8_all","all_scored","pregame_features","v15_features")]
        blobs = {p:source(p) for p in names}
        return blobs,[catalog[p] for p in ["PIN_MANIFEST.json",*names]],run["created_utc"]
    finally:
        db.close()


def capture(data):
    folder = data/"daily/NHL/runs/2027-01-02/20270102T154421Z/capture/captures/20270102T154439Z_d14bb1"
    meta = json.loads(pin((folder/"0005_NHL_coupon_prematch_cache_key.meta.json").read_bytes(),META))
    assert meta["body_sha256"]==RAW and meta["http_status"]==200 and meta["outcome"]=="OK"
    assert meta["attempt_id"]=="20270102T154439Z_d14bb1:0005"
    raw = pin((folder/"0005_NHL_coupon_prematch_cache_key.body").read_bytes(),RAW)
    assert len(raw)==meta["body_bytes"]
    events = [e for block in json.loads(raw) for e in block["events"]]
    assert len(events)==len({e["id"] for e in events})==14
    return meta,{e["id"]:e for e in events}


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


def run(root,data):
    if not __debug__:
        raise RuntimeError("Assertions required")
    files,sources,created = fetch(data)
    meta,events = capture(data)
    def doc(name):
        return json.loads(files[name+".json"])
    daily = doc("native/daily_receipt")
    audit = doc(S+"audit")
    assert daily["status"]=="COMPLETE_OFFLINE_RESEARCH" and daily["date"]==DAY
    assert daily["frozen_assets_verified"]==8 and not daily["mutates_authority"]
    assert daily["outputs"]["audit.json"]==next(r["sha256"] for r in sources if r["stage_path"]==S+"audit.json")
    assert audit["frozen_day0_sha256"]=="ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579"
    assert audit["v15_artifact_sha256"]=="88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff"
    stamp = meta["received_utc"]
    freeze = root/("NHL_WINDOW_CHECK_"+CHECK)
    receipt = json.loads(pin((freeze/"live02_receipt.json").read_bytes(),
                             "f5e443f1616dfcb2f2aed1707e5430a00b471231cacef25b8d302ed43d06b55d"))
    log = json.loads(pin((freeze/"native_reads.json").read_bytes(), READS))
    assert log["run"] == RUN
    for r in sources:
        if r["stage_path"] in log["reads"]:
            digest, registered, read = log["reads"][r["stage_path"]]
            assert (digest, registered) == (r["sha256"], r["registered_utc"])
            assert utc(created) < utc(read) < utc(receipt["received"])
            r["read_utc"] = read
        else:
            r["read_utc"] = ""
    coupon = json.loads(pin((freeze/"accepted_reads.json").read_bytes(),
                            "570d0723a74c6a8439d8b3cdfdc06cdd44d6ddb17f8a62b633a679baf637482a"))
    assert coupon[meta["body_file"]][0] == RAW and meta["cdn_age_seconds"] <= 300
    checked = json.loads(pin((freeze/"source_check.json").read_bytes(),
                             "fbfb6d3945a35efdfbc3b9322dd9719508ce377b4ad0c6b74a6529fc16c09299"))
    assert checked["jan02_run"] == RUN and len(checked["jan02_catalog"]) == 44
    assert all(checked["jan02_catalog"][r["stage_path"]] == r["sha256"] for r in sources)
    completed = checked["time"]
    assert utc(coupon[meta["body_file"]][1]) < utc(coupon["0005_NHL_coupon_prematch_cache_key.meta.json"][1]) < utc(receipt["received"]) < utc(completed)
    assert all(r["sha256"] in checked["jan02_verified"] for r in sources[1:])
    league = json.loads(pin((freeze/"live02.json").read_bytes(),LIVE))["games"]
    assert receipt["sha256"]==LIVE and receipt["status"]==200
    assert utc(meta["snapshot_as_of_utc"])<=utc(stamp)<utc(daily["started_utc"])<utc(created)<utc(receipt["received"])
    assert all(utc(daily["started_utc"])<=utc(r["registered_utc"])<=utc(created) for r in sources if r["stage_path"].startswith(S))
    p = doc("paste_run_receipt")
    for n,k in (("official_raw","official_schedule_raw"),("board","board"),("capture_evidence","capture_evidence"),
                ("schedule","schedule")):
        pin(files["paste_intake/"+n+".json"],p[k+"_sha256"])
    pin(files["native/intake/board.json"],daily["intake"]["normalized_sha256"])
    assert p["board_sha256"]==daily["intake"]["raw_sha256"]
    previous = saved("jan02_slate_enrollment_20270102T152835Z.csv","082e33d3e56140bd4400582a47aa050b09174f19ce7ac34bd522d80d04e44c79")
    eligible = {x["game_id"]:x for x in saved("prospective_totals_dec22_jan17_schedule.csv",
        "5f1bb0af81bcecdbfa7eb1865751c83fcfd30771b81410bf8828721e99dfa082") if x["league_date"]==DAY}
    feed = doc("paste_intake/capture_evidence")
    assert not feed["rejected"] and not feed["missing_games"] and feed["slate_mode"]=="FULL"
    intake = doc("native/intake/board")
    state = doc("native/run/asof/state_receipt")
    assert state["cutoff_exclusive"]==DAY and state["games"]==654
    # Examine dates only. Do not evaluate any prospective outcome.
    dates = [x["date"] for x in records(files["native/run/asof/results.csv"])]
    assert len(dates)==654 and max(dates)=="2027-01-01"
    models = {n:records(files[S+n+".csv"]) for n in ("day0_all","week8_all","v15_all","all_scored",
                                                     "v15_features","pregame_features")}
    assert list(map(len,models.values()))==[168,252,28,252,14,14]
    ledger,watch = [],[]
    assert len(league)==len(eligible)==len(intake)==len(previous)==len(feed["accepted"])==14
    for r in previous:
        gid = r["id"]
        g, = [x for x in league if str(x["id"])==gid]
        initial, = [x for x in doc("paste_intake/official_raw")["games"] if str(x["id"])==gid]
        a,h,start = r["away"],r["home"],r["start_utc"]
        assert (a,h,start)==tuple(eligible[gid][k] for k in ("away","home","scheduled_start_utc"))
        for x in (initial,g):
            assert (a,h,start)==(x["awayTeam"]["abbrev"],x["homeTeam"]["abbrev"],x["startTimeUTC"])
            assert x["gameState"]=="FUT" and x["gameType"]==2 and x["gameScheduleState"]=="OK"
        assert utc(receipt["received"])<utc(start)
        game = a+" @ "+h
        b, = [x for x in intake if (x["away"],x["home"],x["start_utc"])==(a,h,start)]
        assert b["game_id"]=="NHL:"+DAY+":"+a+"@"+h
        proof, = [e for e in feed["accepted"] if e["game"]==game]
        q = market(events.pop(b["event_id"]),proof,meta,g)
        o,u = q["Over"],q["Under"]
        line = o["line"]
        for quote,side in ((o,"away"),(u,"home")):
            assert (quote["line"],quote["odds_american"])==(b["quote_"+side]["total_line"],b["quote_"+side]["total_price"])
        f, = [x for x in models["pregame_features"] if x["event_id"]==b["event_id"]]
        v, = [x for x in models["v15_features"] if x["game"]==b["game_id"]]
        assert f["date"]==f["feature_cutoff_exclusive"]==DAY and (f["away"],f["home"])==(a,h)
        assert not f["away_goals"] and not f["home_goals"] and not f["outcome"]
        assert num(v["market_total_line"])==num(f["total_line"])==num(line)
        assert all("2026-09-01"<=f[t+"_history_through"]<DAY for t in ("away","home"))
        row = dict(id=gid,date=DAY,away=a,home=h,start_utc=start,event_id=b["event_id"],line=line,
                   market_id=o["market_id"],over_outcome=o["outcome_id"],under_outcome=u["outcome_id"],
                   over_price_id=o["price_id"],under_price_id=u["price_id"],as_of=meta["snapshot_as_of_utc"],
                   received=stamp,attempt=meta["attempt_id"],url=meta["url"],response_sha256=RAW,
                   run=RUN,registered=created,manifest=PIN,cutoff=DAY,away_through=f["away_history_through"],
                   home_through=f["home_history_through"],settlement="FULL_GAME_INCLUDING_OT_SO_VERIFY_AT_CLOSE",
                   actual_start="PENDING",authorization="RESEARCH_ONLY")
        for key,version in (("day0",D0),("v15",V15),("week8",W8)):
            row[key+"_release"] = version
            row[key+"_over"],row[key+"_push"],row[key+"_under"] = score(models,game,b,q,version)
            digest, registered, read = log["reads"][S+key+"_all.csv"]
            row[key+"_sha256"] = digest
            row[key+"_registered"] = registered
            row[key+"_received"] = read
        row["delivery_received"] = checked["time"]
        row["over_odds"],row["under_odds"] = o["odds_american"],u["odds_american"]
        assert utc(completed) < utc(start)
        check_pair(row,r,receipt["received"])
        ledger.append(row)
        watch.append(dict(r,last_check=completed,last_pregame_check=completed,
                          status="FROZEN_PAIR_PENDING_ACTUAL_START"))
    assert not events and len(set(x["id"] for x in ledger))==14
    assert len({x["event_id"] for x in ledger})==14
    assert Counter(x["line"] for x in ledger)=={6.5:7,6.:6,5.5:1}
    return {"jan02_native_pairs":ledger, "jan02_native_sources":sources,
            "jan02_slate_enrollment_20270102T155837Z":watch}


def check_pair(row, prior, league_time):
    assert row["id"] == prior["id"] and row["start_utc"] == prior["start_utc"]
    assert prior["status"] == "NO_EARLY_PAIR_FOUND" and prior["state"] == "FUT"
    assert row["day0_release"] == D0 and row["v15_release"] == V15
    assert row["day0_sha256"] != row["v15_sha256"]
    assert row["away_through"] < DAY and row["home_through"] < DAY
    assert utc(row["day0_received"]) != utc(row["v15_received"])
    for model in ("day0", "v15", "week8"):
        assert utc(prior["last_check"]) < utc(row["received"]) < utc(row[model+"_registered"])
        assert utc(row[model+"_registered"]) <= utc(row["registered"]) < utc(row[model+"_received"])
        assert utc(row[model+"_received"]) < utc(league_time) < utc(row["delivery_received"]) < utc(row["start_utc"])


if __name__=="__main__":
    for name, rows in run(*map(Path,sys.argv[1:])).items():
        write_once(name,table(rows))
