"""Retrospective post-selection calibration only. No router, segment discovery or betting."""
from collections import Counter,defaultdict
from datetime import date,datetime,timedelta
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

import edition_24h as timing
import track_chronology as chronology
from count_distribution import chronology as team_history
from count_forward import HERE, calibration, clustered, holm, local, records, screen, table
from workbook_formula_trace import BASE,MASTER,PRED,checked
from ml_pl_editions_replay import replay_track
from structural_totals_replay import replay as reproduce_totals

PROTOCOL = "bd06626316c6d5098d53b4fdbef2826fc15ec5ce27a69ec876c705bf9bd52f0d"
PINS = {
    "track_chronology_summary":"e0c235b32e63973a9a1c7701b43a270a9e14c46c851b9784ae788aea5cafd591",
    "track_chronology_archive":"803f892688d0cdd565b801a2142e46ef62d2e8ffd8ab7cc1f53190efa8d4c439",
    "edition_24h_boards":"ebc490c9f1ace248e5dedb006e215edcba49a9b60f42f3ac75e02cce79e77ad6",
    "edition_24h_reports":"0d8ba62f905819f8004812e0103165b9b63f570c003a89eabf16a973c6b6cbd8",
}
CONTRACTS = dict(ML=("H","A","",""),PL=("H","A","-1.5","1.5"),OU=("O","U","6.5","6.5"))
COUNTS = {2024:dict(ML=73,PL=41,OU=41),2025:dict(ML=90,PL=54,OU=27)}
BANDS = ("below40","40to60","60plus")


def model_check(package,master,predictions):
    """Check archived outcome probabilities, without executing the unavailable v0.1 rules."""
    with ZipFile(package) as z:
        base = {r["game_id"]:r for r in records(checked(z,BASE))}
    assert master.keys()==base.keys()
    audit = []
    counts = defaultdict(Counter)
    for market in ("ML","PL"):
        track = market+"_outcome"
        saved = {p["game_id"]:p for p in predictions if p["track"]==track}
        replay_track(track,master,base,saved,counts)
        for y in chronology.ROLES:
            stats = counts[market.lower(),y]
            audit.append(dict(year=y,market=market,games=stats["outcome_rows"],
                              max_error=stats["outcome_max_error"]))
    totals = reproduce_totals(package)
    for y in chronology.ROLES:
        errors = [x[3] for x in totals.values() if x[0]==y]
        audit.append(dict(year=y,market="OU",games=len(errors),max_error=max(errors)))
    assert all(r["games"]==(1398 if r["year"]==2025 else 1400) and r["max_error"]<1e-8 for r in audit)
    return audit


def verify(package,root):
    local(HERE/"../../decisions/2026-12-29-nhl-structural-calibration-protocol.md",PROTOCOL)
    for k,rows in zip(("summary","archive"),chronology.audit(package),strict=True):
        name = "track_chronology_"+k
        assert table(rows).encode()==local(HERE/(name+".csv"),PINS[name])
    for k,body in timing.reports(root).items():
        name = "edition_24h_"+k
        assert body.encode()==local(HERE/(name+".csv"),PINS[name])
    with ZipFile(package) as z:
        raw = checked(z,MASTER)
        predictions = records(checked(z,PRED))
    master = {r["game_id"]:r for r in records(raw)}
    d = pd.read_csv(BytesIO(raw))
    d = d[d.season_end.between(2022,2025)]
    assert len(d)==5599
    team_history(d)
    flow,_ = screen(root,d)  # Includes both clubs' official finals and actual prior-game end minutes.
    return master,predictions,{str(r["game_id"]):r for r in flow}


def implied(american):
    a = 100 if american=="EVEN" else int(american)
    assert abs(a)>=100
    return Fraction(100 if a>0 else -a,100+abs(a))


def band(p):
    return BANDS[0] if p<Fraction(2,5) else BANDS[1] if p<Fraction(3,5) else BANDS[2]


def build(q,p,m,clock):
    market = q["market"]
    gid = q["game_id"]
    year = int(gid[:4])+1
    assert year in COUNTS and q["edition"]=="selected" and q["season"]==m["season_label"]
    assert q["structural_candidate"]==q["contract_match"]==q["team_clock"]=="1"
    assert q["forecast_issuance"]=="UNVERIFIED" and q["replay"]=="BLOCKED" and not q["missing_team"]
    assert p["track"]==market+"_outcome" and gid==m["game_id"]==p["game_id"]==str(clock["game_id"])
    assert p["date"]==q["date"]==m["date"]==clock["date"]
    assert q["role"]==p["validation_role"]==m["validation_role"] and p["evaluation_status"]==chronology.ROLES[year]
    assert (m["away_abbr"],m["home_abbr"])==(q["away"],q["home"])==(p["away_abbr"],p["home_abbr"])
    assert p["game_type"]==m["game_type"]=={"02":"R","03":"P"}[gid[4:6]]
    assert q["capture_utc"]==q["selected_utc"]==clock["capture"] and q["event_id"]==q["selected_event"]
    assert clock["status"]==("BLOCKED_LEAGUE" if q["pending_league"] else "ELIGIBLE")
    assert market=="OU" or not q["pending_league"]
    cap = timing.utc(q["capture_utc"])
    assert cap<datetime.fromisoformat(q["cutoff_utc"])<=datetime.fromisoformat(q["start_utc"])
    assert cap.timestamp()*1000<int(q["book_start_ms"]) and q["start_utc"]==p["start_time_utc"]
    assert all(q[f] for f in ("original_url","request_utc","retrieved_utc","replay_url","event_id","market_id",
                              "outcome_id","price_id","other_outcome_id","other_price_id","response_sha256"))
    assert tuple(q[k] for k in ("side","other","handicap","other_handicap"))==CONTRACTS[market]
    assert q["forecast_line"]==p["line"]==q["handicap"] and float(p["push_probability"])==0
    chronology.conditions(p,year)
    for side in ("home","away"):
        for f in ("model_srs","srs_slope_7d","games_before","back_to_back","days_since_game",
                  "gf_last5","gf_last10","ga_last5","ga_last10"):
            key = side+"_"+f
            assert m[key]==p[key] or (m[key] and p[key] and abs(float(m[key])-float(p[key]))<1e-8)
    assert all(p[k]==m[k] for k in ("home_goals","away_goals"))
    h,a = int(m["home_goals"]),int(m["away_goals"])
    assert h!=a
    y = int(dict(ML=h>a,PL=h-a>=2,OU=h+a>=7)[market])
    assert float(p["target"])==y
    left,right = implied(q["american"]),implied(q["other_american"])
    fair = left/(left+right)
    model = float(p["SegmentChampion_probability"])
    assert 0<model<1 and 0<fair<1
    day = date.fromisoformat(q["date"])
    fields = ("game_id","date","season","role","away","home","market","side","handicap","american",
              "other","other_handicap","other_american","capture_utc","cutoff_utc","start_utc","book_start_ms",
              "event_id","market_id","outcome_id","price_id","other_outcome_id","other_price_id","response_sha256",
              "original_url","replay_url","request_utc","retrieved_utc","pending_league","forecast_issuance","replay")
    return dict(**{k:q[k] for k in fields},year=year,week=str(day-timedelta(days=day.weekday())),
                phase=p["game_type"],stage=p["evaluation_status"],schema=p["champion_schema"],
                fit_through=p["prediction_fit_through_season"],feature_before=p["feature_cutoff_exclusive"],
                openers=clock["openers"],forecast=model,market_fair=float(fair),band=band(fair),observed=y)


def project(master,predictions,clocks):
    forecasts = {(p["game_id"],p["track"]):p for p in predictions}
    assert len(forecasts)==len(predictions)==13604
    rows = []
    for q in timing.read("edition_market_pairs"):
        if q["edition"]!="selected" or q["season"]=="2022-23" or q["structural_candidate"]!="1":
            continue
        gid = q["game_id"]
        rows.append(build(q,forecasts[gid,q["market"]+"_outcome"],master[gid],clocks[gid]))
    assert len(rows)==len({(r["game_id"],r["market"]) for r in rows})==326
    assert Counter((r["year"],r["market"]) for r in rows)=={(y,k):n for y,d in COUNTS.items() for k,n in d.items()}
    return sorted(rows,key=lambda r:(r["date"],r["game_id"],r["market"]))


def evaluate(rows):
    summary,bands,tests = [],[],[]
    for year in COUNTS:
        for k in CONTRACTS:
            part = [r for r in rows if r["year"]==year and r["market"]==k]
            def col(f):
                return np.array([r[f] for r in part])
            y,w,p,m = map(col,("observed","week","forecast","market_fair"))
            g = len(set(w))
            info = dict(year=year,market=k,games=len(y),dates=len(set(col("date"))),weeks=g,fragile=g<12)
            losses = []
            for name,prob in (("structural",p),("market",m)):
                loss = -np.log(np.where(y==1,prob,1-prob))
                losses.append(loss)
                intercept,slope = calibration(y,prob)
                summary.append(dict(**info,model=name,observed=y.mean(),predicted=prob.mean(),
                    bias=(prob-y).mean(),brier=((prob-y)**2).mean(),log_loss=loss.mean(),
                    intercept=intercept,slope=slope))
            for name in BANDS:
                mask = col("band")==name
                def avg(v):
                    return v[mask].mean() if mask.any() else None
                bands.append(dict(year=year,market=k,band=name,n=mask.sum(),market_fair=avg(m),
                    forecast=avg(p),observed=avg(y),forecast_minus_market=avg(p-m),actual_minus_market=avg(y-m)))
            if year==2025:
                delta = losses[0]-losses[1]
                stats = clustered(delta,w)
                tests.append(dict(**info,mean=delta.mean(),
                    **{f:stats.get(f) for f in ("low","high","omit_min","omit_max","p_raw")}))
    assert len(tests)==3
    adjusted = holm({r["market"]:1. if r["p_raw"] is None else r["p_raw"] for r in tests})
    for r in tests:
        r["holm"] = adjusted[r["market"]] if r["p_raw"] is not None else None
    return summary,bands,tests


def reports(package,root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    with threadpool_limits(limits=1):
        master,predictions,clocks = verify(package,root)
        audit = model_check(package,master,predictions)
        rows = project(master,predictions,clocks)
        summary,bands,tests = evaluate(rows)
    return dict(pairs=table(rows),summary=table(summary),bands=table(bands),tests=table(tests),
                reproduction=table(audit))


if __name__=="__main__":
    for suffix,body in reports(*map(Path,sys.argv[1:])).items():
        path = HERE/f"structural_calibration_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
