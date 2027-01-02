"""Audit a fixed PL release against saved predictions and captured contract metadata only."""
from collections import Counter,defaultdict
from datetime import date,datetime
from decimal import Decimal as D
import json
from math import erf,fsum,sqrt
from pathlib import Path
import sys
from zipfile import ZipFile

import pl_selection_bounds as pb
from slate_composition import HERE,ARCHIVE,MASTER,records,local,csv_report,write_once,monday
from archive_residual import sha
import workbook_formula_trace as w

PLAN="d4aff2f2c1ddbbb60de5a65e8bda35071a0bdf8c3a6cf1ec2b9714cb7e508575"
PACKAGE="004723f17b196fa125aee6b2357b61f69aee453882e8a626800ff4e1afb12366"
VERSION="NHL-PL-AUTH-V1-2026-10-07"
SCORES="NHL_PL_2025_FROZEN_SCORES_V1.csv"
SPEC="NHL_PL_MODEL_SPEC_V1.json"
BUNDLE="NHL_PL_MODEL_AUTHORITY_V1_PACKAGE"
FILES={SCORES:"4c26563dbaa1c8a802913c16c18e523218ef3c0045766c024d216d627da36748",
       SPEC:"3b724b820a42087883198bf37a798937019f6450f8b1d59bda4af6a6ff35036b",
       "NHL_PL_MODEL_AUTHORITY_V1_README.md":"ff508bc034a9f938d3ffe715d28ab7f9f56dd4aa94dbb30e4f88ae004a9a4dea",
       "NHL_MODEL_AUTHORITY_STATUS_V5.md":"e84992700c484502f9cdb851796ad50aa7232f7981bd0405a8b7e5090cbae856"}
PREDS="d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902"
FOLDS="955b973225aab7d01d2d27ed6b2fc711e54f706ac320e14d6036c4e040ccc757"
RESIDUALS="593e0fbb6a97e67a803b0f91aaa76adcec1484aceaccce412099e0e79623a441"
FORECAST={"anchor":"Anchor","legacy_segment":"SegmentChampion","offset":"OffsetLinear",
          "gradient":"GradientResidual","rate_benchmark":"RateBenchmark"}
FIELDS={k+"_probability_home_minus_1_5":v+"_probability" for k,v in FORECAST.items()}
FEATURES=("strength_diff","slope_diff","forecast_gap")
SAME=("date","phase","analysis_week","week_origin","source_week","srs_input_regime",
      "source_control_wager_count","recommended_kelly")
TEXT={"away":"away_abbr","home":"home_abbr",**{k:k for k in SAME},
      **{"legacy_champion_"+s:"champion_"+s for s in ("cell","backoff_level","evidence_n")}}


def release(root):
    folder=root/"NHL_RESEARCH_20261204"
    f=folder/(BUNDLE+".zip")
    assert sha(f.read_bytes())==PACKAGE
    with ZipFile(f) as z:
        assert sorted(z.namelist())==sorted(FILES)
        data={k:z.read(k) for k in FILES}
    for k,b in data.items():
        assert sha(b)==FILES[k]
    for k in (SPEC,SCORES):
        assert (folder/BUNDLE/k).read_bytes()==data[k]
    outer=folder/"NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE.zip"
    assert sha(outer.read_bytes())=="d085f66a6b28f809aa5746b9c13c9d6219ccd79e61a8611c236fb30caa4f3d48"
    with ZipFile(outer) as z:
        assert z.read(f.name)==f.read_bytes()==(outer.with_suffix("")/f.name).read_bytes()
        v9=z.read("NHL_UNIFIED_AUTHORITY_V9.json")
        assert sha(v9)=="7dc801d26e3671c3cbcc835065c95c38d4b807a2f4373cc33dd06605cff48fd3"
        role=json.loads(v9)["puck_line"]
    other=(root/"GAMBLING_PROJECT_SETTINGS_EXPORT_20261128/source_texts"/("46_"+SPEC)).read_bytes()
    assert sha(other)=="d7e5c265118fcc6dcba3547f503cc00c9513fa225a6d3c0a7aa5bdec2a5f8c84"
    assert other.replace(b"\r\n",b"\n")==data[SPEC]
    spec=json.loads(data[SPEC])
    assert spec["authority_version"]==role["authority"]==VERSION
    assert spec["probability_champion"]==role["probability_champion"]=="Anchor"
    assert spec["reference_target"]=="home -1.5 cover"
    assert not any(spec["wagering"][k] or role[k] for k in ("tier_A","tier_B_plus","tier_B"))
    assert spec["wagering"]["recommended_kelly"]==role["recommended_production_kelly"]==0
    return records(data[SCORES])


def original(home):
    old=home/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
    other=home/"Downloads/NHL_MODEL_CURRENT_AUTHORITATIVE.zip"
    assert sha(old.read_bytes())==ARCHIVE
    assert sha(other.read_bytes())=="4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255"
    with ZipFile(old) as z,ZipFile(other) as z2:
        assert sha(z.read("nhl_validation/model_nhl.py"))=="e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa"
        assert sha(z.read("nhl_validation/segment_nhl.py"))=="daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657"
        data=z.read(w.PRED)
        assert sha(data)==PREDS and data==z2.read(w.PRED)
        assert sha(z.read(w.MASTER))==MASTER
    rows=[r for r in records(data) if r["track"]=="PL_outcome"]
    by_id={r["game_id"]:r for r in rows}
    assert len(rows)==len(by_id)==4198
    return by_id


def model_checks(p,bias,sd):
    # Residual of the archived discrete-normal equation at the archived probability.
    # No projection to a different handicap or forecast of a new game.
    assert p["base_fit_through_season"]==p["base_calibration_through_season"]==p["prediction_fit_through_season"]=="2024"
    assert p["evaluation_status"]=="2025 final test" and D(p["line"])==D("-1.5")
    assert p["anchor"]==p["Anchor_probability"]==p["base_home_minus1_5"]
    assert p["prior_home_minus1_5_rate"]==p["RateBenchmark_probability"]
    assert p["feature_cutoff_exclusive"]==p["date"]
    for side in ("home","away"):
        assert p[side+"_history_through"]<p["date"]
    raw,adj=D(p["raw_home_goal_margin_forecast"]),D(p["margin_forecast"])
    assert abs(adj-raw-bias)<=D("0.000000002") and D(p["margin_sd"])==sd
    assert abs(adj-D("1.5")-D(p["forecast_gap"]))<=D("0.000000002")
    def cdf(x):
        return (1+erf((x-float(adj))/(float(sd)*sqrt(2))))/2
    mass={k:max(1e-15,cdf(k+.5)-cdf(k-.5)) for k in range(-30,31) if k}
    # segment_nhl.py rescales each sign separately to the calibrated win probability.
    wins=fsum(v for k,v in mass.items() if k>0)
    covers=fsum(v for k,v in mass.items() if k>=2)
    anchor=float(p["anchor"])
    def error(key):
        return abs(covers*float(p[key])/wins-anchor)
    calibrated=error("base_home_probability")
    assert calibrated<1e-9
    return calibrated,error("base_home_probability_raw"),abs(covers/fsum(mass.values())-anchor)


def compare(row,p):
    assert row["authority_version"]==VERSION and row["game_id"]==p["game_id"]
    assert row["recommended_kelly"]=="0"
    assert all(row[k]==p[v] for k,v in TEXT.items())
    result={}
    for k,field in {**FIELDS,**{k:k for k in FEATURES}}.items():
        x,y=D(row[k]),D(p[field])
        if k in FIELDS:
            assert 0<=x<=1 and 0<=y<=1
        result[k]=abs(x-y)
        assert result[k]<=D("5e-11")
    return result


def histories(rows,preds):
    latest={}
    for r in sorted(rows,key=lambda r:r["date"]):
        p=preds[r["game_id"]]
        for side in ("away","home"):
            team=r[side]
            assert p[side+"_history_through"]==latest.get(team,"")
            assert latest.get(team,"")<r["date"]
            latest[team]=r["date"]
    return len(latest)


def agreement(rows,preds,official):
    assert histories(rows,preds)==32
    [fold]=[r for r in records(local(HERE/"base_training_folds.csv",FOLDS)) if r["key"]=="2025"]
    [params]=[r for r in records(local(HERE/"base_training_residuals.csv",RESIDUALS))
              if r["key"]=="2025" and r["outcome"]=="home_goal_margin"]
    assert fold["last_fit_date"]<fold["first_target_date"] and params["residual_n"]=="5153"
    seen=set()
    differences=defaultdict(list)
    details=[]
    for row in rows:
        gid=row["game_id"]
        assert gid not in seen
        seen.add(gid)
        g=official[gid]
        assert (row["date"],row["away"],row["home"])==(g["date"],g["away_abbr"],g["home_abbr"])
        p=preds[gid]
        errors=compare(row,p)
        residue,raw_gap,plain_gap=model_checks(p,D(params["bias"]),D(params["sd"]))
        for k,v in errors.items():
            differences[k].append(v)
        details.append(dict(game_id=gid,day=row["date"],phase=row["phase"],regime=row["srs_input_regime"],
                     week_origin=row["week_origin"],anchor_abs_error=f"{residue:.4g}",
                     raw_win_check_error=f"{raw_gap:.4g}",no_win_alignment_error=f"{plain_gap:.4g}",
                     probability_precision_differences=sum(errors[k]!=0 for k in FIELDS),
                     feature_precision_differences=sum(errors[k]!=0 for k in FEATURES),issuance="UNVERIFIED"))
    assert len(seen)==1398 and seen=={gid for gid,p in preds.items() if p["season_end"]=="2025"}
    assert seen=={gid for gid,g in official.items() if g["season_label"]=="2024-25"}
    summary=[dict(field=k,rows=len(v),equal=sum(x==0 for x in v),rounding=sum(x>0 for x in v),
                  max_difference=str(max(v))) for k,v in differences.items()]
    return summary,details


def classify(handicap,clock,available):
    assert handicap in (D("-1.5"),D("1.5")) and clock in ("0","1")
    if not available:
        return "OUTSIDE_V1_FILE"
    if handicap>0:
        return "DIFFERENT_LINE"
    if clock=="0":
        return "INPUTS_UNCONFIRMED"
    return "ISSUANCE_UNVERIFIED"


def captures(root,official,gids):
    boards=pb.original_pairs(root)
    extra=records(local(HERE/"summer_coupons_sides.csv",
                  "a7e922774e6b56b8278e3a33d7eebad5b9aec37b7da8f3ff5ed1985ac8fac9a2"))
    start={(r["game_id"],r["capture_utc"],r["response_sha256"],r["book_event_id"]):r["book_start_ms"]
            for r in extra if r["market"]=="Puck Line" and r["side"]=="H"}
    assert len(start)==8
    rows=[]
    for (gid,m),group in sorted(boards.items()):
        if m!="PL":
            continue
        g=official[gid]
        for b,p in group:
            stamp,digest,eid=b["capture_utc"],b["response_sha256"],b["event_id"]
            cap=pb.ar.summer.alt.utc(stamp)
            book=int(start[gid,stamp,digest,eid] if b["edition"]=="early_summer" else p["book_start_ms"])
            t=datetime.fromisoformat(g["start_time_utc"])
            assert cap.timestamp()*1000<book and cap<datetime.fromisoformat(b["cutoff_utc"])<=t
            assert (b["date"],b["away"],b["home"])==(g["date"],g["away_abbr"],g["home_abbr"])
            assert (p["side"],p["other"])==("H","A") and D(p["handicap"])==-D(p["other_handicap"])
            assert b["forecast_issuance"]=="UNVERIFIED"
            lead=int((t-cap).total_seconds())
            assert lead==int(b["game_seconds"])
            state=classify(D(p["handicap"]),b["common_clock"],gid in gids)
            rows.append(dict(game_id=gid,season=b["season"],week=monday(date.fromisoformat(b["date"])),
                capture=stamp,edition=b["edition"],response_sha256=digest,event=eid,
                market=p["market_id"],home_outcome=p["outcome_id"],away_outcome=p["other_outcome_id"],
                home_price_id=p["price_id"],away_price_id=p["other_price_id"],
                home_handicap=p["handicap"],lead_seconds=lead,book_start_ms=book,
                input_screen=b["common_clock"],state=state,verified_issuance=0,replay="BLOCKED"))
    assert len(rows)==272 and len({r["game_id"] for r in rows})==218
    return rows


def summarize(rows):
    for selection in ("selected","all"):
        partition=[r for r in rows if selection=="all" or r["edition"]=="selected"]
        for label,subset in (("archive",partition),
                ("in_v1",[r for r in partition if r["state"]!="OUTSIDE_V1_FILE"]),
                ("home_minus",[r for r in partition if r["state"] in ("INPUTS_UNCONFIRMED","ISSUANCE_UNVERIFIED")]),
                ("inputs",[r for r in partition if r["state"]=="ISSUANCE_UNVERIFIED"]),
                ("inputs_24h",[r for r in partition if r["state"]=="ISSUANCE_UNVERIFIED" and r["lead_seconds"]<=86400])):
            by_response=Counter(r["response_sha256"] for r in subset)
            by_week=defaultdict(set)
            for r in subset:
                by_week[r["week"]].add(r["game_id"])
            yield dict(selection=selection,scope=label,captures=len(subset),games=len({r["game_id"] for r in subset}),
                    weeks=len(by_week),max_games_week=max(map(len,by_week.values()),default=0),
                    responses=len(by_response),multiple_games=sum(n>1 for n in by_response.values()),
                    max_games_response=max(by_response.values(),default=0),issuance=sum(r["verified_issuance"] for r in subset))


def audit(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-pl-v1-protocol.md",PLAN)
    pb.registered()
    root=home/"Documents/ChatGPT/Gambling/outputs"
    rows=release(root)
    official={k:g for day in pb.clock.index().values() for k,g in day.items()}
    assert len(official)==4198
    summary,details=agreement(rows,original(home),official)
    quotes=captures(root,official,{r["game_id"] for r in rows})
    return dict(fields=summary,checks=details,captures=quotes,coverage=list(summarize(quotes)))


if __name__=="__main__":
    for name,rows in audit(Path.home()).items():
        data=csv_report(rows)
        print(name,len(rows),sha(data.encode()))
        if "--save" in sys.argv:
            write_once("pl_v1_"+name,data)
