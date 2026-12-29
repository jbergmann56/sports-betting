"""PL V1 fixed retrospective comparison. No dispatch, new forecasts, selection or sizing."""
from collections import Counter, defaultdict
from datetime import date
from math import fsum, isfinite, log, log1p, sqrt
from pathlib import Path
import sys

from scipy.stats import t
import structural_calibration as sc
import pl_v1_trace as v
from slate_composition import HERE,local,csv_report,write_once,monday

PLAN="422ee5731d1a1f72cead471024f0b1f5fd86adae02a4d431a1c3d71952776d49"
CAPTURES="191f6bc25c824234596b06901faa9dd814a3e053fd89f6d349ef92d25de74eff"
MODELS=("Anchor","OffsetLinear","GradientResidual")
COUNTS={2024:(1400,41),2025:(1398,54)}


def probability(value):
    p=float(value)
    if not isfinite(p) or not 0<p<1:
        raise ValueError("Invalid probability")
    return p


def target(game,master):
    # sc.verify checks both independently retained club feeds against the master.
    assert game["game_id"]==master["game_id"]
    gid=game["game_id"]
    assert game["game_type"]==master["game_type"]=={"02":"R","03":"P"}[gid[4:6]]
    for k in ("date","away_abbr","home_abbr","away_goals","home_goals","start_time_utc"):
        assert game[k]==master[k],(gid,k)
    h,a=int(master["home_goals"]),int(master["away_goals"])
    assert h!=a and min(h,a)>=0
    outcome=int(h-a>=2)
    assert game["line"]=="-1.5" and float(game["target"])==outcome
    return outcome


def quote(q,c,clock):
    assert q["edition"]==c["edition"]=="selected" and q["market"]=="PL"
    assert q["game_id"]==c["game_id"]==str(clock["game_id"])
    assert q["structural_candidate"]==q["contract_match"]==q["team_clock"]==c["input_screen"]=="1"
    assert not q["pending_league"] and not q["missing_team"] and clock["status"]=="ELIGIBLE"
    assert q["capture_utc"]==q["selected_utc"]==clock["capture"]==c["capture"]
    assert q["event_id"]==c["event"]==q["selected_event"] and q["market_id"]==c["market"]
    assert q["response_sha256"]==c["response_sha256"]
    assert q["forecast_issuance"]=="UNVERIFIED" and c["replay"]=="BLOCKED"
    assert (q["side"],q["handicap"],q["other"],q["other_handicap"])==("H","-1.5","A","1.5")
    assert q["handicap"]==c["home_handicap"]
    for side,prefix in (("home",""),("away","other_")):
        assert q[prefix+"price_id"]==c[side+"_price_id"] and c[side+"_price_id"]
        assert q[prefix+"outcome_id"]==c[side+"_outcome"] and c[side+"_outcome"]
    assert c["home_price_id"]!=c["away_price_id"] and c["home_outcome"]!=c["away_outcome"]
    assert 0<int(c["lead_seconds"]) and int(q["book_start_ms"])==int(c["book_start_ms"])
    left,right=sc.implied(q["american"]),sc.implied(q["other_american"])
    return probability(left/(left+right))


def prepare(home):
    if not __debug__:
        raise RuntimeError("Require assertions")
    local(HERE/"../../decisions/2026-12-29-nhl-pl-v1-validation-protocol.md",PLAN)
    root=home/"Documents/ChatGPT/Gambling/outputs"
    audited=v.audit(home)
    assert csv_report(audited["captures"]).encode()==local(HERE/"pl_v1_captures.csv",CAPTURES)
    package=home/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
    master,tracks,clocks=sc.verify(package,root)
    export={r["game_id"]:r for r in v.release(root)}
    caps={r["game_id"]:r for r in audited["captures"] if r["edition"]=="selected"
          and r["season"] in ("2023-24","2024-25") and r["input_screen"]=="1" and r["home_handicap"]=="-1.5"}
    queries=[r for r in sc.timing.read("edition_market_pairs") if r["market"]=="PL"
             and r["season"] in ("2023-24","2024-25") and r["edition"]=="selected"
             and r["structural_candidate"]=="1"]
    by_id={r["game_id"]:r for r in queries}
    assert by_id.keys()==caps.keys() and len(queries)==len(by_id)==95
    rows=[]
    for p in tracks:
        year=int(p["season_end"])
        if year not in COUNTS or p["track"]!="PL_outcome":
            continue
        gid=p["game_id"]
        assert int(gid[:4])+1==year
        sc.chronology.conditions(p,year)
        y=target(p,master[gid])
        if year==2025:
            assert int(export[gid]["target_home_minus_1_5_cover"])==y
        row=dict(game_id=gid,year=year,date=p["date"],phase=p["game_type"],
                 week=monday(date.fromisoformat(p["date"])),fit=p["prediction_fit_through_season"],
                 observed=y,**{m:probability(p[m+"_probability"]) for m in MODELS},
                 market="",lead_seconds="",capture="",response="",issuance="UNVERIFIED")
        if gid in caps:
            q,c=by_id[gid],caps[gid]
            assert (q["away"],q["home"],q["date"],q["start_utc"])==(
                p["away_abbr"],p["home_abbr"],p["date"],p["start_time_utc"])
            assert row["week"]==c["week"]
            row.update(market=quote(q,c,clocks[gid]),lead_seconds=int(c["lead_seconds"]),
                       capture=c["capture"],response=c["response_sha256"])
        rows.append(row)
    assert len({r["game_id"] for r in rows})==len(rows)
    for year,counts in COUNTS.items():
        part=[r for r in rows if r["year"]==year]
        assert (len(part),sum(bool(r["response"]) for r in part))==counts
    return sorted(rows,key=lambda r:(r["date"],r["game_id"]))


def mean(seq):
    return fsum(seq)/len(seq)


def scores(part,model):
    p=[probability(r[model]) for r in part]
    y=[r["observed"] for r in part]
    assert all(k in (0,1) for k in y)
    errors=[a-b for a,b in zip(p,y)]
    losses=[-log(a) if b else -log1p(-a) for a,b in zip(p,y)]
    return dict(model=model,observed=mean(y),predicted=mean(p),bias=mean(errors),
                brier=mean([x*x for x in errors]),log_loss=mean(losses)),losses


def paired(diff,weeks):
    assert len(diff)==len(weeks)>0 and all(isfinite(d) for d in diff)
    groups=defaultdict(list)
    for w,d in zip(weeks,diff):
        groups[w].append(d)
    g,n=len(groups),len(diff)
    avg=mean(diff)
    result=dict(delta=avg,se="",low="",high="",omit_min="",omit_max="",raw_p="",
                status="TOO_FEW_WEEKS",fragile=int(g<12))
    if g<2:
        return result
    omitted=[(fsum(diff)-fsum(v))/(n-len(v)) for v in groups.values()]
    result.update(omit_min=min(omitted),omit_max=max(omitted))
    ss=fsum(fsum(x-avg for x in v)**2 for v in groups.values())
    se=sqrt(ss*g/(g-1))/n
    if se<=1e-15:
        result["status"]="ZERO_VARIANCE"
        return result
    width=float(t.ppf(.975,g-1))*se
    result.update(se=se,low=avg-width,high=avg+width,
                  raw_p=float(2*t.sf(abs(avg/se),g-1)),status="ESTIMABLE")
    return result


def adjust(tests):
    assert len(tests)==4
    prev=0.
    for i,r in enumerate(sorted(tests,key=lambda r:1. if r["raw_p"]=="" else r["raw_p"])):
        p=1. if r["raw_p"]=="" else r["raw_p"]
        prev=max(prev,min(1.,(4-i)*p))
        r["holm_p"]=prev
        r["reject"]=int(prev<=.05 and r["status"]=="ESTIMABLE")


def response_groups(rows):
    by=defaultdict(list)
    for r in rows:
        if r["response"]:
            by[r["response"],r["capture"]].append(r)
    result=[]
    for (digest,stamp),part in sorted(by.items()):
        weeks=sorted({r["week"] for r in part})
        result.append(dict(response=digest,capture=stamp,year=part[0]["year"],games=len(part),
                    games_24h=sum(0<r["lead_seconds"]<=86400 for r in part),
                    calendar_weeks=len(weeks),weeks=" ".join(weeks)))
    return result


def evaluate(rows):
    assert len(rows)==len({r["game_id"] for r in rows})
    responses=response_groups(rows)
    # Fail closed rather than treating a shared response as independent across weeks.
    assert all(r["calendar_weeks"]==1 for r in responses)
    metrics,tests,weekly=[],[],[]
    for year in COUNTS:
        full=[r for r in rows if r["year"]==year]
        market=[r for r in full if r["response"]]
        for label,part in (("all",full),("matched",market),
                           ("within_24h",[r for r in market if 0<r["lead_seconds"]<=86400])):
            weeks=[r["week"] for r in part]
            block=Counter(weeks)
            captures=Counter((r["response"],r["capture"]) for r in part if r["response"])
            info=dict(year=year,cohort=label,games=len(part),covers=sum(r["observed"] for r in part),
                      weeks=len(block),largest_week=max(block.values()),first=min(r["date"] for r in part),
                      last=max(r["date"] for r in part),responses=len(captures) if label!="all" else "",
                      largest_response=max(captures.values()) if label!="all" else "")
            losses={}
            for model in MODELS+(() if label=="all" else ("market",)):
                summary,losses[model]=scores(part,model)
                metrics.append(dict(**info,**summary))
            if year!=2025 or label=="within_24h":
                continue
            ref="market" if label=="matched" else "Anchor"
            for name in MODELS[1:]:
                d=[x-y for x,y in zip(losses[name],losses[ref],strict=True)]
                tests.append(dict(**info,model=name,baseline=ref,**paired(d,weeks)))
                for w,n in sorted(block.items()):
                    subset=[x for x,k in zip(d,weeks) if k==w]
                    weekly.append(dict(year=year,cohort=label,model=name,baseline=ref,week=w,games=n,
                            mean_delta=mean(subset),without_week=(fsum(d)-fsum(subset))/(len(d)-n)
                            if n<len(d) else ""))
    adjust(tests)
    return dict(metrics=metrics,tests=tests,weeks=weekly,responses=responses)


if __name__=="__main__":
    result=evaluate(prepare(Path.home()))
    for name,rows in result.items():
        data=csv_report(rows)
        print(name,len(rows),v.sha(data.encode()))
        if "--save" in sys.argv:
            write_once("pl_v1_validation_"+name,data)
