"""NHL-GS-MARGIN-1Y-v1. Forward historical comparison, without altering V13."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from math import isfinite
from pathlib import Path
from statistics import fmean

import numpy as np
from threadpoolctl import threadpool_limits

import gs_handicap as h
from gs_handicap import dep, integer, v, write_once

VERSION = "NHL-GS-MARGIN-1Y-v1"
PLAN = "338d364c3dd9d20ed24fef3bc9180a736974900f78f2580fbb7096634b438f0c"
DATED = "99e338d5082792d551327a9c1ba021138239c019c9dd168566bf4270720e6243"
METRICS = ("rps","spread_brier","decisive_log")
EXCLUDE = {"2024":{"2024-01-18","2024-03-29"},"2025":set()}
SIZES = {"2024":(1311,181,1300),"2025":(1310,178,1312)}


def fit(train,year):
    if not train or any(r["season_end"]!=str(int(year)-1) or r["status"]!="TRAIN" for r in train):
        raise ValueError("Expected preceding season only")
    if len({r["game_id"] for r in train})!=len(train):
        raise ValueError("Duplicate training game")
    # Away-oriented PMFs for the original convolution. Independent check in home coordinates.
    counts = np.zeros((5,25),dtype=int)
    home = defaultdict(Counter)
    for r in train:
        k = r["bucket"]
        assert k in range(5) and abs(r["margin"])<=12
        counts[k,12-r["margin"]]+=1
        home[k][r["home_goals"]-r["away_goals"]]+=1
    if set(home)!=set(range(5)):
        raise ValueError("Missing bucket")
    total = len(train)
    pooled = counts.sum(axis=0)/total
    size = counts.sum(axis=1)
    probs = (counts+100*pooled)/(size[:,None]+100)
    hist = {None:sum(home.values(),Counter())}
    for k,values in home.items():
        hist[k] = {x:total*values[x]+100*c for x,c in hist[None].items()}
    for k,weights in hist.items():
        p = pooled if k is None else probs[k]
        check = [weights.get(-x,0)/sum(weights.values()) for x in range(-12,13)]
        np.testing.assert_allclose(p,check,atol=1e-14,rtol=0)
    return probs,pooled,hist,tuple(map(int,size))


def verify_day(games,year,cutoff):
    if not games or len({r["date"] for r in games})!=1 or len({r["game_id"] for r in games})!=len(games):
        raise ValueError("Invalid game slate")
    if any(r["season_end"]!=year or r["date"]<=cutoff for r in games):
        raise ValueError("Training and evaluation overlap")
    missing = [r["game_id"] for r in games if r["status"]=="BLOCKED_MISSING_ML"]
    if not missing:
        assert all(r["status"]==("EVALUATION" if year=="2025" else "TRAIN") for r in games)
    return missing


def predict(games,actual,bins,pool,hist,use_bins):
    indexes = [g["bucket"] if use_bins else None for g in games]
    pmf = v.distribution([bins[k] if k is not None else pool for k in indexes])
    exact = integer.exact([hist[k] for k in indexes])
    radius = len(pmf)//2
    assert all(abs(m)<=radius for m in exact)
    np.testing.assert_allclose(pmf,[float(exact.get(j,0)) for j in range(-radius,radius+1)],rtol=0,atol=1e-12)
    result = v.score(pmf,actual)
    tails = h.tails(pmf,exact,result["home"])
    result["spread_brier"] = fmean((p-int(actual+line>0))**2 for line,p in zip(h.LINES,tails,strict=True))
    return result,tails


def fold(games,year,reference,thresholds):
    train = [g for g in games if g["status"]=="TRAIN" and int(g["season_end"])==int(year)-1]
    cutoff = max(r["date"] for r in train)
    bins,pool,hist,size = fit(train,year)
    slates = defaultdict(list)
    for g in games:
        if g["season_end"]==year:
            slates[g["date"]].append(g)
    assert sum(map(len,slates.values()))==1312
    rows,excluded = [],[]
    for day,group in sorted(slates.items()):
        missing = verify_day(group,year,cutoff)
        if missing:
            excluded.append(dict(target=year,date=day,games=len(group),missing=" ".join(sorted(missing))))
            continue
        d = date.fromisoformat(day)
        actual = sum(g["margin"] for g in group)
        row = dict(version=VERSION,year=year,date=day,week=str(d-timedelta(days=d.weekday())),
                   games=len(group),margin=actual,training_end=cutoff,source_role=group[0]["role"])
        for tag in ("one","pooled"):
            metrics,probs = predict(group,actual,bins,pool,hist,tag=="one")
            row.update({tag+"_"+m:metrics[m] for m in METRICS})
            for line,p in zip(h.LINES,probs,strict=True):
                row[f"{tag}_{line}"] = p
        if year=="2025":
            ref = reference[day]
            assert (actual,len(group),row["week"])==(ref["margin"],ref["games"],ref["week"])
            row["v13_rps"] = ref["v13_rps"]
            row["v13_decisive_log"] = ref["v13_decisive_log"]
            row["v13_spread_brier"] = fmean(thresholds[day,x]["v13_brier"] for x in h.LINES)
        rows.append(row)
    assert {r["date"] for r in excluded}==EXCLUDE[year]
    assert (len(train),len(rows),sum(r["games"] for r in rows))==SIZES[year]
    fit_info = dict(version=VERSION,target=year,training=len(train),start=min(r["date"] for r in train),
                    cutoff=cutoff,first_test=rows[0]["date"],last_test=rows[-1]["date"],
                    test_dates=len(rows),test_games=sum(r["games"] for r in rows),
                    ties=sum(r["margin"]==0 for r in rows),bins=" ".join(map(str,size)))
    return rows,excluded,fit_info


def compare(rows,tag,metric):
    subset = [r for r in rows if metric!="decisive_log" or r["margin"]!=0]
    a,b = [[r[k+"_"+metric] for r in subset] for k in ("one",tag)]
    out = dict(year=rows[0]["year"],baseline=tag,score=metric,omitted=len(rows)-len(subset))
    if not a or not all(isfinite(x) for x in a+b):
        return dict(**out,status="NONFINITE_OR_EMPTY")
    diff = [dict(date=r["date"],week=r["week"],difference=x-y)
            for r,x,y in zip(subset,a,b,strict=True)]
    result = h.paired(diff,"difference")
    result.pop("metric")
    return dict(**out,candidate=fmean(a),reference=fmean(b),**result)


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    v.local(v.HERE.parents[1]/"decisions/2026-12-29-nhl-gs-one-year-protocol.md",PLAN)
    dated,_,_ = h.run(home)
    assert v.csv_report(dated).encode()==v.local(v.HERE/"gs_handicap_dates.csv",DATED)
    thresholds = {(r["date"],r["home_handicap"]):r for r in dated}
    fits,skipped,days,summary,tests = [],[],[],[],[]
    with threadpool_limits(limits=1):
        games,dates = dep.replay(home/"Downloads",home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED")
        reference = {r["date"]:r for r in dates}
        for year in ("2024","2025"):
            rows,excluded,fit_info = fold(games,year,reference,thresholds)
            fits.append(fit_info)
            skipped.extend(excluded)
            days.extend(rows)
            for line in h.LINES:
                summary.append(dict(year=year,home_handicap=line,n=len(rows),
                    observed=fmean(int(r["margin"]+line>0) for r in rows),
                    one=fmean(r[f"one_{line}"] for r in rows),pooled=fmean(r[f"pooled_{line}"] for r in rows)))
            for tag in (("pooled","v13") if year=="2025" else ("pooled",)):
                for m in METRICS:
                    tests.append(compare(rows,tag,m))
    assert len(tests)==9
    corrected = v.holm({i:r.get("p",1.) for i,r in enumerate(tests)})
    for i,r in enumerate(tests):
        if "p" in r:
            r["holm"] = corrected[i]
    return fits,skipped,days,summary,tests


if __name__=="__main__":
    for k,rows in zip(("fits","excluded","dates","thresholds","tests"),run(Path.home()),strict=True):
        write_once("gs_one_year_"+k,v.csv_report(rows))
