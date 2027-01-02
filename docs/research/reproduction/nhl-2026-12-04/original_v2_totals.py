"""Verify archived NHL-OU-AUTH-V2 targets, field lineage and timing. No new scores."""
from collections import Counter
from datetime import datetime as dt, timedelta, timezone
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from count_forward import records, table
from day0_totals_attribution import BOARDS
from direct_day0 import saved
from league_srs_clock import end_report
from november_linkage import pin, num, write_once
from structural_totals_replay import MASTER, SCHEDULE

RELEASE = "NHL-OU-AUTH-V2-2026-10-07"
PACKAGE = "2ee416d4e51e6d70ef0bcd49982484b01b7ebe4abb192e1bf1480d310148eecd"
CLEAN = "9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f"
GAMES = "79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8"
PRED = "d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902"
RECEIPT = "9a70939626285251a2d70e3c920cd15136fc8aafd25198cbc7079791fcb2944d"
TARGET = "633/1400"


def archive(root,dl):
    base = root/"NHL_RESEARCH_20261204"
    name = "NHL_TOTAL_MODEL_AUTHORITY_V2_PACKAGE.zip"
    raw = pin((base/name).read_bytes(),PACKAGE)
    with ZipFile(base/"NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE.zip") as parent:
        assert parent.read(name)==raw
    with ZipFile(BytesIO(raw)) as z:
        manifest = z.read("NHL_TOTAL_MODEL_AUTHORITY_V2_MANIFEST.txt").decode()
        members = re.findall(r"([^\s]+)\t(\d+) bytes\tsha256=([a-f0-9]{64})",manifest)
        assert len(members)==5 and len(z.namelist())==6
        for filename,size,sha in members:
            assert len(pin(z.read(filename),sha))==int(size)
        spec = json.loads(z.read("NHL_TOTAL_MODEL_SPEC_V2.json"))
        assert spec["authority_version"]==RELEASE and spec["effective_date"]=="2026-10-07"
        assert spec["authoritative_historical_master"]["csv"]==Path(MASTER).name
        assert spec["probability_authority"]["champion"]=="PrevSeasonLeagueDistribution"
        assert spec["value_authority"]["primary_value_challenger"]=="GradientResidual"
        rules = records(z.read("NHL_TOTAL_VALUE_CHALLENGER_REGISTRY_V2.csv"))
        assert Counter(x["value_model"] for x in rules)=={"GradientResidual":2,"OffsetLinear":2}
        assert all(x["production_promotion"]=="False" for x in rules)
        v2 = records(z.read("NHL_TOTAL_2025_FROZEN_SCORES_V2.csv"))
    with ZipFile(dl/"NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip") as z:
        master = pin(z.read(MASTER),CLEAN)
        schedule = json.loads(pin(z.read(SCHEDULE),GAMES))
        member, = [n for n in z.namelist() if "WALK_FORWARD_SEGMENT_PREDICTIONS" in n]
        preds = records(pin(z.read(member),PRED))
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        assert z.read(MASTER)==master
    return records(master),schedule,v2,preds


def chronology(root,master,schedule):
    assert len(master)==len({x["game_id"] for x in master})==6551
    sample = [x for x in master if x["season_end"] in ("2024","2025")]
    history = [x for x in schedule if x["season"] in (2024,2025) and x["game_type"] in ("R","P")]
    games = {str(x["game_id"]):x for x in history}
    assert len(sample)==len(games)==len(history)==2798
    assert set(games)=={x["game_id"] for x in sample}
    for x in sample:
        g = games[x["game_id"]]
        assert g["game_state"]=="OFF" and g["season"]==int(x["season_end"]) and g["game_type"]==x["game_type"]
        assert (g["away_team_abbr"],g["home_team_abbr"])==(x["away_abbr"],x["home_abbr"])
        assert (g["away_score"],g["home_score"])==(int(x["away_goals"]),int(x["home_goals"]))
        assert int(x["total_goals"])==g["away_score"]+g["home_score"]
        assert (dt.fromisoformat(g["game_time"]).date()-dt.fromisoformat(x["date"]).date()).days in (0,1)
    train,test = [[x for x in sample if x["season_end"]==year] for year in ("2024","2025")]
    assert all(x["validation_role"]=="development" for x in train)
    assert all(x["validation_role"]=="holdout_2025" for x in test)
    assert max(x["date"] for x in train)<min(x["date"] for x in test)
    last = max((games[x["game_id"]] for x in train),key=lambda x:x["game_time"])
    assert str(last["game_id"])=="2023030417"
    folder = root/"NHL_V2_PRIOR_20261229T125830Z"
    pin((folder/"2023030417.json").read_bytes(),RECEIPT)
    report = end_report(folder,dict(game_id="2023030417",start_time_utc=last["game_time"]))
    end = dt.fromisoformat(report["end_minute_utc"])+timedelta(minutes=1)
    assert end<min(dt.fromisoformat(games[x["game_id"]]["game_time"]) for x in test)
    return train,test,end


def distribution(train):
    assert len(train)==1400 and all(x["season_end"]=="2024" for x in train)
    assert len({x["game_id"] for x in train})==len(train)
    reg,post = [Counter(int(x["total_goals"]) for x in train if x["game_type"]==kind) for kind in ("R","P")]
    assert (reg.total(),post.total())==(1312,88)
    return [dict(goals=y,regular=reg[y],playoffs=post[y],games=reg[y]+post[y])
            for y in range(max(reg+post)+1)]


def counts(hist,line):
    return tuple(sum(x["games"] for x in hist if fn(x["goals"])) for fn in
                 (lambda y:y>line,lambda y:y==line,lambda y:y<line))


def fields(v2,test,preds,hist):
    hold = {x["game_id"]:x for x in test}
    assert len(v2)==len(hold)==len({x["game_id"] for x in v2})==1398
    assert counts(hist,6.5)==(633,0,767)
    candidates = [p for p in preds if p["season_end"]=="2025" and p["track"] in ("OU_outcome","OU_price")]
    lookup = {(p["game_id"],p["track"]):p for p in candidates}
    assert len(lookup)==len(candidates)==1457
    result = []
    for x in sorted(v2,key=lambda r:r["game_id"]):
        gid = x["game_id"]
        g = hold[gid]
        assert x["authority_version"]==RELEASE and 1400*float(x["champion_p_over_6_5"])==633
        assert (x["date"],x["away"],x["home"])==(g["date"],g["away_abbr"],g["home_abbr"])
        assert int(x["total_goals"])==int(g["total_goals"])
        assert int(x["over_6_5_result"])==int(int(g["total_goals"])>6.5)
        has = x["price_available"]=="True"
        assert has==((gid,"OU_price") in lookup)==(g["over_roi_eligible"]==g["under_roi_eligible"]=="1")
        p = lookup[gid,"OU_price" if has else "OU_outcome"]
        assert all(p[k]=="2024" for k in ("base_fit_through_season","base_calibration_through_season",
                                          "prediction_fit_through_season"))
        assert p["date"]==x["date"] and p["phase"]==x["phase"]
        assert num(x["gradient_value_probability"])==num(p["GradientResidual_probability"])
        assert num(x["push_probability"])==num(p["push_probability"])
        if has:
            assert all(num(x[a])==num(g[b]) for a,b in (("quoted_line","total_line"),("over_odds","over_price"),
                                                          ("under_odds","under_price")))
            assert num(x["quoted_line"])==num(p["line"]) and "unverified" in x["quote_provenance_health"]
            assert "conditional on non-push" in x["gradient_probability_basis"]
        else:
            assert "Diagnostic Over 6.5" in x["gradient_probability_basis"] and not x["quoted_line"]
        line = float(x["quoted_line"]) if has else None
        frequency = counts(hist,line)[1] if has else None
        result.append(dict(game_id=gid,date=x["date"],phase=x["phase"],role=g["validation_role"],
                           champion_reference=TARGET,quoted_line=line,gradient_track=p["track"],
                           fit_through=p["prediction_fit_through_season"],saved_push=x["push_probability"],
                           prior_count_at_line=frequency,prior_games=1400,issuance="UNVERIFIED",replay="BLOCKED"))
    return result


def contracts(rows,end):
    hold = {r["game_id"]:r for r in rows}
    sides = [x for x in saved("selected_game_boards.csv",BOARDS) if x["season"]=="2024-25" and x["market"]=="Total"]
    pair = {(x["game_id"],x["side"]):x for x in sides}
    assert len(sides)==len(pair)==208
    earlier = saved("day0_totals_v2.csv","809411620f23dad7222141dff58715b57934f9a6da879104a8cde85e430bf1e5")
    prices = {x["game_id"]:x for x in earlier}
    clocks = saved("league_srs_clock.csv","48ec025d74b04e8448101036f4e288bcf56ea53eb6c98ae21ec808c35453247b")
    clock = {x["game_id"]:x for x in clocks}
    out = []
    for gid in sorted({x["game_id"] for x in sides}):
        a,b = pair[gid,"O"],pair[gid,"U"]
        assert all(a[k]==b[k] for k in ("league_date","home","away","capture_utc","book_event_id","market_id",
                                       "response_sha256","handicap","game_start_utc","book_start_ms","cutoff_utc"))
        assert hold[gid]["date"]==a["league_date"]==clock[gid]["date"]
        assert a["capture_utc"]==clock[gid]["capture_utc"]
        stamp = dt.strptime(a["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        assert end<stamp<min(dt.fromisoformat(a["game_start_utc"]),dt.fromisoformat(a["cutoff_utc"]),
                             dt.fromtimestamp(int(a["book_start_ms"])/1000,timezone.utc))
        if gid in prices:
            assert float(prices[gid]["line"])==hold[gid]["quoted_line"]
            agreement = prices[gid]["archive"]
            assert agreement!="NO_MATCHED_GAME"
        else:
            assert hold[gid]["quoted_line"] is None
            agreement = "NO_V2_PRICE"
        reference = num(a["handicap"])==6.5
        out.append(dict(game_id=gid,date=a["league_date"],away=a["away"],home=a["home"],
                        prior_end_upper_utc=end.isoformat(),capture_utc=a["capture_utc"],cutoff_utc=a["cutoff_utc"],
                        event=a["book_event_id"],market=a["market_id"],response=a["response_sha256"],
                        archive_line=a["handicap"],v2_line=hold[gid]["quoted_line"],agreement=agreement,
                        fixed_target_match=int(reference),earlier_team_clock_pass=clock[gid]["team_clock_pass"],
                        champion_prior_complete=1,forecast_receipt="UNVERIFIED",replay="BLOCKED"))
    assert len(out)==104
    return out


def monitored(phase,gap,line):
    return phase=="Weeks 1-7" and -.5<=gap<.5 and 6<=line<=6.5


def audit_scores(root,preds,v2):
    from math import log
    from statistics import mean
    from price_totals_replay import implied
    raw = pin((root/"NHL_RESEARCH_20261204/NHL_TOTAL_MODEL_AUTHORITY_V2_PACKAGE.zip").read_bytes(),PACKAGE)
    with ZipFile(BytesIO(raw)) as z:
        rules = records(z.read("NHL_TOTAL_VALUE_CHALLENGER_REGISTRY_V2.csv"))
    flags = {x["game_id"]:x["frozen_value_regime_flag"] for x in v2 if x["price_available"]=="True"}
    data = [r for r in preds if r["track"]=="OU_price"]
    assert len({r["game_id"] for r in data})==len(data)==360
    assert Counter(r["season_end"] for r in data)=={"2023":301,"2025":59}
    for r in data:
        assert int(r["prediction_fit_through_season"])==int(r["season_end"])-1
        line,gap = float(r["line"]),float(r["forecast_gap"])
        assert abs(float(r["total_forecast"])-line-gap)<1e-7
        assert abs(abs(gap)-.5)>1e-7
        r["monitor"] = monitored(r["phase"],gap,line)
        if r["season_end"]=="2025":
            assert flags[r["game_id"]]==str(r["monitor"])
        r["calendar"] = dt.fromisoformat(r["date"]).strftime("%G-W%V")
        a,b = implied(float(r["over_price"])),implied(float(r["under_price"]))
        assert abs(a/(a+b)-float(r["Anchor_probability"]))<1e-9
    out = []
    for year in ("2023","2025"):
        for rule in rules:
            method = rule["value_model"]
            restricted = rule["scope"]=="Frozen high-interest regime"
            assert restricted or rule["scope"]=="All quoted OU opportunities"
            if restricted:
                assert rule["segment_rule"]=="Weeks 1-7; forecast gap [-0.5,+0.5); total line 6.0-6.5"
            group = [r for r in data if r["season_end"]==year and (not restricted or r["monitor"])]
            scored = [r for r in group if float(r["total_goals"])!=float(r["line"])]
            weeks = sorted({r["calendar"] for r in scored})
            def scores(r,name):
                p = float(r[name+"_probability"])
                assert 0<p<1
                y = int(float(r["total_goals"])>float(r["line"]))
                return (p-y)**2,-log(p if y else 1-p),p-y
            def stats(name):
                return [mean(scores(r,name)[j] for r in scored) for j in range(3)]
            b,l,bias = stats(method)
            base,market,market_bias = stats("Anchor")
            key = "year_"+year+"_"
            assert int(rule[key+"nonpush_games"])==len(scored)
            assert max(abs(b-float(rule[key+"brier"])),abs(l-float(rule[key+"log_loss"])))<1e-9
            def delta(r):
                return scores(r,method)[1]-scores(r,"Anchor")[1]
            omitted = [mean(delta(r) for r in scored if r["calendar"]!=w) for w in weeks]
            out.append(dict(season_end=year,method=method,scope="monitored" if restricted else "all",
                games=len(group),decisions=len(scored),pushes=len(group)-len(scored),
                dates=len({r["date"] for r in scored}),weeks=len(weeks),first=min(r["date"] for r in group),
                last=max(r["date"] for r in group),brier=b,market_brier=base,log_loss=l,market_loss=market,
                bias=bias,market_bias=market_bias,delta=l-market,omit_week_low=min(omitted),
                omit_week_high=max(omitted),issuance="UNVERIFIED",replay="BLOCKED"))
    return out


def run(root,dl):
    if not __debug__:
        raise RuntimeError("Assertions required")
    m,s,v,p = archive(root,dl)
    train,test,end = chronology(root,m,s)
    hist = distribution(train)
    verified = fields(v,test,p,hist)
    ledger = contracts(verified,end)
    scores = audit_scores(root,p,v)
    for name,rows in (("distribution",hist),("fields",verified),("contracts",ledger),("audit",scores)):
        write_once("original_v2_"+name,table(rows))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
