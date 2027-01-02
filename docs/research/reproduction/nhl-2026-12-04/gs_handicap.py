"""Predeclared V13 thresholds. Retrospective distribution diagnostics only."""
from collections import defaultdict
from math import fsum, sqrt
from pathlib import Path
from statistics import fmean

import numpy as np
from scipy.stats import t
from threadpoolctl import threadpool_limits

import gs_v13_bovada_check as integer
import gs_v13_dependence as dep
import gs_v13_margin as v
from november_linkage import write_once

PLAN = "4596e994d3159b2cf94a9e9f7e41d6aa929869243beadf8163caf137aeca1f17"
ORIGINAL = {
    "games": "d5632cf9cdcc2064a538053446f5610ae91d8b6d24e93917c83d62636d12a3f7",
    "dates": "d9f9a85386de54bf7a6cf03b546e897fbcce63e005ec6ad73eb3ad6d4039a321",
    "tests": "cb70c8ec1de09f9009e8e4444b67619ab19e4d1ff7af86520b0dc9a6ccfa002f"
}
LINES = (1.5, -.5, -4.5, -7.5)


def tails(pmf,exact,home):
    radius = len(pmf)//2
    assert len(pmf)==radius*2+1 and min(pmf)>=0 and abs(fsum(pmf)-1)<1e-12
    assert sum(exact.values())==1 and min(exact.values())>=0
    probs = []
    for h in LINES:
        p = fsum(mass for i,mass in enumerate(pmf) if i-radius+h>0)
        # Independent convolution uses home margins throughout, with exact rational masses.
        q = sum(weight for margin,weight in exact.items() if margin>=int(.5-h))
        assert abs(float(q)-p)<1e-12
        probs.append(p)
    assert sorted(probs,reverse=True)==probs and abs(probs[1]-home)<1e-12
    return probs


def slate(ref,games,bins,pool,hist):
    if len(games)!=ref["games"] or len({r["game_id"] for r in games})!=len(games):
        raise ValueError("Incomplete or duplicate slate")
    if any(r["status"]!="EVALUATION" or r["date"]!=ref["date"] for r in games):
        raise ValueError("Wrong date or role")
    actual = sum(r["home_goals"]-r["away_goals"] for r in games)
    assert actual==ref["margin"]
    probs = {}
    for key in ("v13","pooled"):
        slots = [r["bucket"] if key=="v13" else None for r in games]
        pmf = v.distribution([bins[k] if k is not None else pool for k in slots])
        exact = integer.exact([hist[k] for k in slots])
        probs[key] = tails(pmf,exact,ref[key+"_home"])
    for h,p,q in zip(LINES,probs["v13"],probs["pooled"],strict=True):
        y = int(actual+h>0)
        yield dict(date=ref["date"],week=ref["week"],games=len(games),margin=actual,
                   home_handicap=h,observed=y,v13=p,pooled=q,calibration=p-y,
                   v13_brier=(p-y)**2,pooled_brier=(q-y)**2,brier_diff=(p-y)**2-(q-y)**2)


def paired(rows,metric):
    if not rows or len({r["date"] for r in rows})!=len(rows):
        raise ValueError("Require one row per league date")
    weeks = defaultdict(list)
    for r in rows:
        weeks[r["week"]].append(r[metric])
    n,g = len(rows),len(weeks)
    x = [r[metric] for r in rows]
    estimate = fmean(x)
    answer = dict(metric=metric,n=n,weeks=g,estimate=estimate)
    if g>1:
        loo = [fmean(r[metric] for r in rows if r["week"]!=week) for week in weeks]
        answer.update(omit_min=min(loo),omit_max=max(loo))
    if g<12:
        return dict(**answer,status="FEW_WEEKS")
    sums = [fsum(d-estimate for d in grp) for grp in weeks.values()]
    se = sqrt(g/(g-1)*fsum(z*z for z in sums))/n
    if se==0 or min(x)==max(x):
        return dict(**answer,status="ZERO_VARIANCE")
    # Independently verify se and p against the prior study's generic paired contrast.
    prior = v.paired("rps",[dict(week=r["week"],v13_rps=r[metric],pooled_rps=0.) for r in rows])
    p = 2*t.cdf(-abs(estimate)/se,g-1)
    assert abs(prior["se"]-se)<1e-12 and abs(prior["p"]-p)<1e-12
    half = se*t.isf(.025,g-1)
    return dict(**answer,status="OK",se=se,low=estimate-half,high=estimate+half,p=p)


def adjust(tests):
    assert len(tests)==8
    values = {i:r.get("p",1.) for i,r in enumerate(tests)}
    adj = v.holm(values)
    for i,r in enumerate(tests):
        if "p" in r:
            r["holm"] = adj[i]


def summarize(rows):
    daily = defaultdict(dict)
    for r in rows:
        slot = daily[r["date"]]
        assert r["home_handicap"] not in slot
        slot[r["home_handicap"]] = r
    assert all(set(s)==set(LINES) for s in daily.values())
    stats,tests = [],[]
    for h in LINES:
        subset = [s[h] for s in daily.values()]
        means = {k:fmean(r[k] for r in subset) for k in
                 ("observed","v13","pooled","calibration","v13_brier","pooled_brier","brier_diff")}
        stats.append(dict(home_handicap=h,dates=len(subset),covers=sum(r["observed"] for r in subset),**means))
        for metric in ("calibration","brier_diff"):
            tests.append(dict(home_handicap=h,**paired(subset,metric)))
    adjust(tests)
    averages = [fmean(q["brier_diff"] for q in s.values()) for s in daily.values()]
    combined = fmean(averages)
    assert abs(combined-fmean(r["brier_diff"] for r in stats))<1e-14
    stats.append(dict(home_handicap="four_per_date",dates=len(daily),brier_diff=combined))
    return stats,tests


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    v.local(v.HERE.parents[1]/"decisions/2026-12-29-nhl-gs-handicap-protocol.md",PLAN)
    for name,h in ORIGINAL.items():
        v.local(v.HERE/("gs_v13_"+name+".csv"),h)
    with threadpool_limits(limits=1):
        games,dates = dep.replay(home/"Downloads",home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED")
        hist = integer.histograms(games)
        train = [r for r in games if r["status"]=="TRAIN"]
        assert len(train)==2621 and max(r["date"] for r in train)=="2024-04-18"
        bins,pool = v.fit(train)
        by_date = defaultdict(list)
        for r in games:
            if r["status"]=="EVALUATION":
                by_date[r["date"]].append(r)
        assert len(by_date)==len(dates)==178 and {r["date"] for r in dates}==by_date.keys()
        rows = [q for r in dates for q in slate(r,by_date[r["date"]],bins,pool,hist)]
        assert len(rows)==712 and len({r["week"] for r in rows})==28
        stats,tests = summarize(rows)
    return rows,stats,tests


if __name__=="__main__":
    for key,data in zip(("dates","summary","tests"),run(Path.home()),strict=True):
        write_once("gs_handicap_"+key,v.csv_report(data))
