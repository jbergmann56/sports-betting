"""Full-season comparison of frozen goal counts and anchor Over 6.5. No live prices."""
from collections import defaultdict
from hashlib import sha256
from math import fsum, log
import sys

import numpy as np
from scipy.stats import poisson

import anchor_ranking as ranking
import count_tie as tie
from count_forward import HERE, local, records, table
from november_linkage import write_once

PLAN = "8d5a708a0d3566b46363889622171e4cd3db229b3948790a5ceb892c29efc9cf"
PRED = "fa1d3878bca82c87f28dd709c5e0e35d4c4ff00a23691a6b037463c8198f2c78"
RANK = "2fc55864eb806a7c80e045b7bcd6678a3917ca3e9c4731214f61244e19538a74"
MODELS = ("anchor","STRUCT_EXP","STRUCT_ONE","TIE_EXP","TIE_ONE")
CONTRASTS = [(k,"anchor") for k in MODELS[1:]]+[("TIE_"+k,"STRUCT_"+k) for k in tie.VERSIONS]
METRICS = ("brier","log_loss","pooled","equal_date")


def over(mass):
    assert mass.ndim==2 and mass.shape[1]==81 and np.isfinite(mass).all() and np.all(mass>=0)
    p = mass[:,7:].sum(axis=1)
    error = abs(p-(1-mass[:,:7].sum(axis=1)))
    assert max(error)<1e-12 and np.all((0<p)&(p<1))
    return p,error


def match(r,anchor,total):
    assert all(r[k]==anchor[k] for k in ("game_id","year","week","date"))
    assert anchor["market"]=="OU" and int(anchor["observed"])==int(total>=7)
    assert total>=1 and int(total)==total and 0<float(anchor["anchor"])<1


def inputs():
    local(HERE/"../../decisions/2026-12-29-nhl-count-ranking-protocol.md",PLAN)
    raw = records(local(HERE/"anchor_season_games.csv",ranking.GAMES))
    baseline = {r["game_id"]:r for r in raw if r["market"]=="OU"}
    rates = tie.inputs()
    # Verifies identical date, ordered clubs, score of each club and finish in both club feeds.
    goals,finish = tie.outcomes(rates)
    predictions,vectors = tie.forecasts(rates)
    assert table(predictions).encode()==local(HERE/"count_tie_predictions.csv",PRED)
    probs,errors = {},[]
    for k in tie.VERSIONS:
        means,_,_,mass = vectors[k]
        assert np.max(poisson.sf(80,means))<1e-12
        for method,m in (("STRUCT",poisson.pmf(np.arange(81)[None,:],means[:,None])),("TIE",mass)):
            p,err = over(m)
            probs[method+"_"+k] = p
            errors.append(err)
    out = []
    for i,r in enumerate(rates):
        if r["year"]=="2023":
            continue
        a = baseline[r["game_id"]]
        match(r,a,goals[i])
        out.append(dict(game_id=r["game_id"],year=r["year"],date=r["date"],week=r["week"],
                        phase=r["phase"],finish=finish[i],total=goals[i],observed=int(a["observed"]),
                        anchor=float(a["anchor"]),**{k:p[i] for k,p in probs.items()},
                        max_mass_error=max(v[i] for v in errors)))
    assert len(out)==len(baseline)==len({r["game_id"] for r in out})==2798
    return out


def summarize(rows,days,model):
    counts = ranking.aggregate(days)
    n = len(rows)
    assert n==counts["games"] and n>0
    preds = [r[model] for r in rows]
    y = [r["observed"] for r in rows]
    assert all(0<p<1 for p in preds) and set(y)<={0,1}
    return dict(**counts,excluded_games=0,ineligible_dates=counts["dates"]-counts["eligible_dates"],
                predicted=fsum(preds)/n,observed=fsum(y)/n,bias=fsum(p-v for p,v in zip(preds,y))/n,
                brier=fsum((p-v)**2 for p,v in zip(preds,y))/n,
                log_loss=-fsum(log(p if v else 1-p) for p,v in zip(preds,y))/n)


def difference(a,b):
    assert all(a[k]==b[k] for k in ("games","dates","weeks","pairs","eligible_dates","observed"))
    return {k:a[k]-b[k] if a[k] is not None and b[k] is not None else None for k in METRICS}


def ranges(full,omitted):
    d = dict(weeks=len(omitted))
    for k,v in full.items():
        values = [x[k] for x in omitted if x[k] is not None]
        d.update({k:v,"min_"+k:min(values,default=None),"max_"+k:max(values,default=None),
                  "unavailable_"+k:len(omitted)-len(values),"ties_"+k:values.count(0),
                  "reversals_"+k:sum(x*v<0 for x in values) if v is not None else None})
    return d


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    games = inputs()
    parent = records(local(HERE/"anchor_ranking_summary.csv",RANK))
    out = dict(games=games,dates=[],summary=[],ordering=[],differences=[],ranges=[])
    for year,size,nd,nw in (("2024",1400,232,38),("2025",1398,224,37)):
        rows = [r for r in games if r["year"]==year]
        groups = defaultdict(list)
        weeks = sorted({r["week"] for r in rows})
        for r in rows:
            groups[r["date"]].append(r)
        assert (len(rows),len(groups),len(weeks))==(size,nd,nw)
        daily = defaultdict(list)
        for date,group in sorted(groups.items()):
            week, = {x["week"] for x in group}
            key = dict(year=year,date=date,week=week,block=week,games=len(group))
            for model in MODELS:
                d = dict(**key,model=model,**ranking.evaluate(group,model))
                daily[model].append(d)
                out["dates"].append(d)
            for a,b in CONTRASTS:
                out["ordering"].append(dict(**key,**ranking.disagreements(group,a,b)))
        parent_row, = [r for r in parent if r["scope"]=="full" and r["model"]=="anchor"
                       and r["market"]=="OU" and r["year"]==year]
        shifts = defaultdict(list)
        for omit in [""]+weeks:
            keep = [r for r in rows if r["week"]!=omit]
            levels = {}
            for model in MODELS:
                levels[model] = summarize(keep,[d for d in daily[model] if d["week"]!=omit],model)
                if not omit:
                    out["summary"].append(ranking.numeric(dict(year=year,model=model,**levels[model])))
            if not omit:
                for field in ("games","eligible_dates","pairs","wins","losses","ties","pooled","equal_date"):
                    assert float(levels["anchor"][field])==float(parent_row[field])
            for a,b in CONTRASTS:
                delta = difference(levels[a],levels[b])
                shifts[a,b].append(delta)
                out["differences"].append(ranking.numeric(dict(year=year,first=a,second=b,omitted=omit,
                    games=len(keep),pairs=levels[a]["pairs"],eligible_dates=levels[a]["eligible_dates"],**delta)))
        for (a,b),values in shifts.items():
            out["ranges"].append(ranking.numeric(dict(year=year,first=a,second=b,**ranges(values[0],values[1:]))))
    assert [len(v) for v in out.values()]==[2798,2280,10,2736,462,12]
    return out


if __name__=="__main__":
    for name,rows in run().items():
        body = table(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("count_ranking_"+name,body)
