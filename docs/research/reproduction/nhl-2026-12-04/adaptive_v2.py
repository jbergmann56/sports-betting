"""Reconcile the archived adaptive league Over 6.5 series and its time boundaries."""
from collections import Counter, defaultdict
from datetime import datetime as dt, timedelta, timezone
from math import log
from pathlib import Path
from statistics import mean
import sys

import original_v2_totals as original
from count_forward import table
from direct_day0 import saved
from league_srs_clock import end_report
from november_day0 import HERE
from november_linkage import num, pin, write_once
from price_totals_replay import implied

PROTOCOL = "ce6b79ae2ba8b6774fe3115203e9ff8b3eeb1d0fe20c9925762f6d0eacfadf3e"
CONTRACTS = "130d8a24a00a57d92a4bdb920868dfad1edba457ab93f0e0943120bbb38616ab"
REPORTS = "0092e3b3d690e6ce0b58f89db4d48b88ab0bf802eb6ed4b3b9047466fc7a8abc"
EXTRA = ["ec099d32ee31927641e2262a5c7c336c5b47fccdaf81e4e3d30e83f701e9e4ec",
         "2db14575c92f0c6c890e4af89e8c348949fe4f572d95998e0e7b32d44982dc55"]


def reconstruct(prior,blocks):
    result = []
    n = overs = 0
    last = None
    for w,group in sorted(blocks.items()):
        first = min(x["date"] for x in group)
        active = w>=8
        if active:
            assert n and last<first
        current = n/(100+n) if active else 0.
        expected = (overs+100*prior)/(n+100) if active else prior
        result.append(dict(block=w,first=first,last=max(x["date"] for x in group),
                           games=len(group),through=last if active else None,
                           earlier_games=n,earlier_overs=overs,prior_weight=1-current,
                           current_weight=current,prior_term=(1-current)*prior,
                           current_term=overs/(n+100) if active else 0.,reconstructed=expected))
        # Update only after assigning every forecast in the block.
        n += len(group)
        overs += sum(int(x["total_goals"])>6.5 for x in group)
        last = result[-1]["last"]
    return result


def verify_weeks(train,test,v2):
    hist = original.distribution(train)
    prior = original.counts(hist,6.5)[0]/len(train)
    assert prior==633/1400
    archive = {x["game_id"]:x for x in v2}
    blocks = defaultdict(list)
    for g in test:
        x = archive[g["game_id"]]
        w = int(g["analysis_week"])
        assert w==int(x["analysis_week"])
        if g["game_type"]=="P":
            assert w==90+int(g["playoff_round"])
        blocks[w].append(g)
    assert set(blocks)==(set(range(1,29))-{20})|set(range(91,95))
    weeks = reconstruct(prior,blocks)
    rows = []
    for t in weeks:
        group = blocks[t["block"]]
        phase, = {archive[g["game_id"]]["phase"] for g in group}
        p, = {float(archive[g["game_id"]]["adaptive_shadow_p_over_6_5"]) for g in group}
        assert abs(t["reconstructed"]-p)<1e-12
        t.update(phase=phase,adaptive=p,error=abs(t["reconstructed"]-p),
                 overs=sum(int(g["total_goals"])>6.5 for g in group))
        for g in group:
            gid = g["game_id"]
            x = archive[gid]
            rows.append(dict(game_id=gid,date=g["date"],phase=phase,block=t["block"],
                origin=g["week_origin"],fixed=float(x["champion_p_over_6_5"]),adaptive=p,
                y=int(x["over_6_5_result"]),issuance="UNVERIFIED",replay="BLOCKED"))
    assert len(rows)==len({x["game_id"] for x in rows})==1398
    return weeks,rows


def reports(root,starts):
    folder = root/"NHL_SRS_LEAGUE_CLOCK_20261229T0446Z"
    extra = root/"NHL_V2_ADAPTIVE_20261229T130724Z"
    ids = [str(n) for n in range(2024020705,2024020720)]
    pin(b"".join((folder/(gid+".json")).read_bytes() for gid in ids[2:]),REPORTS)
    for gid,sha in zip(ids[:2],EXTRA,strict=True):
        pin((extra/(gid+".json")).read_bytes(),sha)
    return {gid:end_report(extra if gid in ids[:2] else folder,
                dict(game_id=gid,start_time_utc=starts[gid].isoformat())) for gid in ids}


def timing(stamp,required,starts,ends):
    recent = []
    for gid in required:
        if starts[gid]<=stamp-timedelta(hours=24):
            continue
        r = ends[gid]
        if dt.fromisoformat(r["start_utc"])>=stamp:
            status = "NOT_STARTED"
        elif dt.fromisoformat(r["end_minute_utc"])+timedelta(minutes=1)<stamp:
            status = "FINISHED"
        else:
            status = "END_UNVERIFIED"
        recent.append(dict(capture=stamp.isoformat(),timing=status,**r))
    return recent


def market_rows(root,schedule,rows,end):
    contracts = saved("original_v2_contracts.csv",CONTRACTS)
    boards = saved("selected_game_boards.csv",original.BOARDS)
    sides = {(r["game_id"],r["side"]):r for r in boards if r["market"]=="Total"}
    starts = {str(g["game_id"]):dt.fromisoformat(g["game_time"]) for g in schedule if g["season"]==2025}
    by_id = {x["game_id"]:x for x in rows}
    ends = reports(root,starts)
    evidence = {}
    ledger,selected = [],[]
    for r in contracts:
        gid = r["game_id"]
        x = by_id[gid]
        stamp = dt.strptime(r["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        assert end<stamp<dt.fromisoformat(r["cutoff_utc"])<=starts[gid]
        a,b = sides[gid,"O"],sides[gid,"U"]
        for q in (a,b):
            assert (q["capture_utc"],q["response_sha256"],q["book_event_id"],q["market_id"])==(
                    r["capture_utc"],r["response"],r["event"],r["market"])
            assert q["handicap"]==r["archive_line"]
        required = [j["game_id"] for j in rows if j["block"]<x["block"]] if x["block"]>=8 else []
        recent = timing(stamp,required,starts,ends)
        for t in recent:
            evidence[stamp,t["game_id"]] = t
        missing = [t for t in recent if t["timing"]!="FINISHED"]
        matched = num(r["archive_line"])==6.5
        status = "BLOCKED_HISTORY" if missing else ("REFERENCE_ONLY" if matched else "DIFFERENT_LINE")
        market = None
        if status=="REFERENCE_ONLY":
            left,right = [implied(float(num(q["american"]))) for q in (a,b)]
            market = left/(left+right)
            selected.append(dict(**x,market=market))
        ledger.append(dict(game_id=gid,date=x["date"],block=x["block"],capture=r["capture_utc"],sha256=r["response"],
                    archive_line=r["archive_line"],history=len(required),recent=len(recent),missing=len(missing),
                    same_target=int(matched),status=status,market=market,issuance="UNVERIFIED",replay="BLOCKED"))
    assert len(ledger)==104 and len(evidence)==15 and len(selected)==30
    return ledger,selected,list(evidence.values())


def evaluate(rows,selected):
    results = []
    groups = [(p,[x for x in rows if x["phase"]==p]) for p in ("Weeks 1-7","Week 8+ regular","Playoffs")]
    groups.extend([("all",rows),("archive",selected),("archive_active",[x for x in selected if x["block"]>=8])])
    for name,group in groups:
        assert group and len(group)==len({x["game_id"] for x in group})
        blocks = sorted({x["block"] for x in group})
        for method in (("adaptive","fixed","market") if name.startswith("archive") else ("adaptive","fixed")):
            def loss(x,k):
                return -log(x[k] if x["y"] else 1-x[k])
            def delta(x):
                return loss(x,method)-loss(x,"fixed")
            omit = [mean(delta(x) for x in group if x["block"]!=w) for w in blocks]
            equal = mean(mean(delta(x) for x in group if x["block"]==w) for w in blocks)
            results.append(dict(sample=name,method=method,n=len(group),dates=len({x["date"] for x in group}),
                blocks=len(blocks),first=min(x["date"] for x in group),last=max(x["date"] for x in group),
                p=mean(x[method] for x in group),rate=mean(x["y"] for x in group),
                bias=mean(x[method]-x["y"] for x in group),brier=mean((x[method]-x["y"])**2 for x in group),
                log_loss=mean(loss(x,method) for x in group),minus_fixed=mean(map(delta,group)),
                equal_block_delta=equal,omit_low=min(omit),omit_high=max(omit)))
    return results


def original_rule(root):
    import json
    from zipfile import ZipFile
    folder = root/"GAMBLING_PROJECT_SETTINGS_EXPORT_20261128/source_texts"
    raw = pin((folder/"14_NHL_TOTAL_MODEL_SPEC_V1.json").read_bytes(),
              "9e3bb0cbfaaf5605da5d1a7bf7758ae1b79e788259d107db2af9f0be1b582012")
    v1 = json.loads(raw)
    assert v1["authority_version"]=="NHL-OU-AUTH-V1-2026-10-07"
    assert v1["probability_champion"]=="PrevSeasonLeagueDistribution"
    assert v1["challengers"]["AdaptiveLeagueDistribution"]==(
        "Primary shadow. Weeks 1-7 prior-season; Week 8+/playoffs prior-week current-season evidence "
        "shrunk by 100 prior-season pseudo-games.")
    assert v1["validation_design"]["2025"]=="frozen final test"
    with ZipFile(root/"NHL_RESEARCH_20261204/NHL_TOTAL_MODEL_AUTHORITY_V2_PACKAGE.zip") as z:
        spec = json.loads(pin(z.read("NHL_TOTAL_MODEL_SPEC_V2.json"),
                          "ac7618501bd890b76292da9f15c88bd5580b9277e706d1f44adcf6680d6bc8e4"))
    for name in ("44_NHL_TOTAL_MODEL_SPEC_V2(1).json","45_NHL_TOTAL_MODEL_SPEC_V2.json"):
        assert json.loads(pin((folder/name).read_bytes(),
                    "63b7b16684b0a56dc3e2d1c44998627f6ca8eef34073b3e275c957fb6badbf4f"))==spec
    assert "AdaptiveLeagueDistribution" in spec["probability_authority"]["shadows"]


def run(root,dl):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pin((HERE/"../../decisions/2026-12-29-nhl-adaptive-v2-protocol.md").read_bytes().replace(b"\r\n",b"\n"),PROTOCOL)
    original_rule(root)
    master,schedule,v2,preds = original.archive(root,dl)
    train,test,end = original.chronology(root,master,schedule)
    original.fields(v2,test,preds,original.distribution(train))
    weeks,rows = verify_weeks(train,test,v2)
    ledger,selected,near = market_rows(root,schedule,rows,end)
    metrics = evaluate(rows,selected)
    for name,data in (("weeks",weeks),("boards",ledger),("clocks",near),("metrics",metrics)):
        write_once("adaptive_v2_"+name,table(data))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
