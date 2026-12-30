"""Attribute forecast differences on verified historical Over 6.5 markets only."""
from collections import defaultdict
from math import fsum
import sys

import count_market_dates as parent
from count_forward import HERE, local, table
from november_linkage import write_once

PLAN = "15a80853644bb657a1115ea1ccff0939b8e453bef49593a7780ce97c16253a4c"
PINS = {
    "days":"88cb135975d9cd46328459e0a4618c4dd8c7d4ebdac5cf0ce7b84a25c916c878",
    "scores":"5aac713bdea56f3b25c04259acf14f4df717f1f566aa074d5e34fdcc7b0afb85",
    "ranges":"3e16f47e2654234290cb4e1018e335570c61f768eb498441f6480e9a00581fd3",
}
PARTS = ("outcome","dispersion","covariance","alignment","within")
GAPS = ("dispersion","alignment","within")
TOL = 1e-12


def components(rows,model):
    ref = parent.day_result(rows,model)
    n = len(rows)
    def centered(k):
        mean = fsum(r[k] for r in rows)/n
        return [r[k]-mean for r in rows]
    y,p = centered("observed"),centered(model)
    outcome = fsum(x*x for x in y)/n
    dispersion = fsum(x*x for x in p)/n
    cov = fsum(x*z for x,z in zip(y,p,strict=True))/n
    within = outcome+dispersion-2*cov
    assert abs(within-ref["within"])<TOL
    group = "mixed" if 0<ref["overs"]<n else "uniform"
    if group=="uniform":
        assert outcome==cov==0
    if n==1:
        assert within==0
    return dict(date=ref["date"],week=ref["week"],games=n,overs=ref["overs"],group=group,
                outcome=outcome,dispersion=dispersion,covariance=cov,alignment=-2*cov,within=within)


def weighted(days,group):
    selected = [r for r in days if group=="all" or r["group"]==group]
    total = sum(r["games"] for r in days)
    n = sum(r["games"] for r in selected)
    result = dict(group=group,dates=len(selected),games=n,singletons=sum(r["games"]==1 for r in selected),
                  weight=n/total if total else None,status="OK" if n else "UNDEFINED_EMPTY")
    for k in PARTS:
        result[k] = fsum(r[k]*r["games"] for r in selected)/n if n else None
    return result


def difference(a,b):
    assert all(a[k]==b[k] for k in ("weight","dates","games","outcome","group"))
    gaps = {}
    for k in GAPS:
        gaps["gap_"+k] = a[k]-b[k] if a["games"] else None
        gaps["weighted_"+k] = (a["weight"]*(a[k]-b[k]) if a["games"] else
                               0. if a["weight"]==0 else None)
    if a["games"]:
        assert abs(gaps["gap_within"]-gaps["gap_dispersion"]-gaps["gap_alignment"])<TOL
    return gaps


def analyze(year,games,refs,out):
    groups = parent.by_date(games)
    by_model = {}
    for model in parent.MODELS:
        days = [components(groups[d],model) for d in sorted(groups)]
        by_model[model] = days
        out["days"].extend(dict(year=year,model=model,**d) for d in days)
    trials = [("full","")]
    trials += [("week",w) for w in sorted({r["week"] for r in games})]
    trials += [("date",r["date"]) for r in by_model["market"] if r["group"]=="mixed"]
    history = defaultdict(dict)
    for kind,omit in trials:
        for model,days in by_model.items():
            if model=="market":
                market = {}
            keep = [r for r in days if kind=="full" or r[kind]!=omit]
            parts = []
            for group in ("all","mixed","uniform"):
                score = weighted(keep,group)
                if model=="market":
                    market[group] = score
                gap = difference(score,market[group])
                row = dict(year=year,model=model,kind=kind,omit=omit,**score,**gap)
                parts.append(row)
                out["scores"].append(row)
                if group=="all" and kind!="date":
                    ref, = [r for r in refs if (r["year"],r["model"],r["omitted"])==(year,model,omit)]
                    assert ref["games"]==score["games"] and abs(ref["within"]-score["within"])<TOL
                    assert abs(ref["gap_within"]-gap["gap_within"])<TOL
                if model!="market":
                    for k in GAPS:
                        history[model,group,k][kind,omit] = gap["gap_"+k]
            for k in GAPS:
                assert abs(parts[0]["gap_"+k]-sum(r["weighted_"+k] for r in parts[1:]))<TOL
    for (model,group,part),vals in history.items():
        base = vals["full",""]
        for kind in ("week","date"):
            xs = {d:v for (k,d),v in vals.items() if k==kind}
            rev = [d for d,v in xs.items() if v is not None and base is not None and v*base<0]
            limits = parent.parent.limits([base,*xs.values()])
            assert len(rev)==(limits["reversals"] or 0)
            out["ranges"].append(dict(year=year,model=model,group=group,part=part,kind=kind,
                                      **limits,reversing_omissions="|".join(rev)))


def run():
    local(HERE/"../../decisions/2026-12-30-nhl-count-market-variance-protocol.md",PLAN)
    # Rebuild all three parent tables on the same verified data used below.
    games,baseline = parent.inputs()
    prior = dict(days=[],scores=[],ranges=[])
    out = dict(days=[],scores=[],ranges=[])
    seasons = {y:[r for r in games if r["year"]==y] for y in ("2024","2025")}
    for year,rows in seasons.items():
        parent.analyze(year,rows,baseline,prior)
    for name,digest in PINS.items():
        assert table(prior[name]).encode()==local(HERE/("count_market_dates_"+name+".csv"),digest)
    for year,rows in seasons.items():
        analyze(year,rows,prior["scores"],out)
    assert [len(rows) for rows in out.values()]==[130,390,144]
    return out


if __name__=="__main__":
    for name,rows in run().items():
        print(name,len(rows))
        if "--save" in sys.argv:
            write_once("count_market_variance_"+name,table(rows))
