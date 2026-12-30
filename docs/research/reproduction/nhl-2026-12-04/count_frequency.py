"""Frozen Over 6.5 forecasts vs the preceding season's official event frequency."""
from hashlib import sha256
import sys

import numpy as np

import anchor_season
import count_ranking as ranking
from count_forward import HERE, clustered, holm, local, records, table
from november_linkage import write_once

PLAN = "c2b9830ec55ed5520500559c72f0eb8017ede68c2f895f1189dad52066856b5b"
LEDGER = "aa8b79e9ea7564255456546312d33bae0bc1fb72d149a8c543e7135661f01baf"
ROLES = {"2024":"Forward validation", "2025":"2025 final test"}


def comparison(p, y, rate):
    assert len(p)==len(y)>0 and 0<rate<1 and np.all((p>0)&(p<1))
    assert np.isin(y,[0,1]).all()
    obs, pred = y.mean(),p.mean()
    level = (pred-obs)**2-(rate-obs)**2
    var = p.var()
    cov = np.mean((p-pred)*(y-obs))
    br = (p-y)**2
    ref = (rate-y)**2
    calc = br.mean()-ref.mean()
    assert abs(calc-level-var+2*cov)<1e-13
    def loss(x):
        return -np.where(y==1,np.log(x),np.log1p(-x))
    summary = dict(predicted=pred,observed=obs,bias=pred-obs,rate_bias=rate-obs,
                   bias_squared_change=level,variance=var,covariance=cov,brier_change=calc)
    return summary,{"brier":(br,ref),"log_loss":(loss(p),loss(rate))}


def prior(previous, current):
    assert previous and current
    assert max(r["date"] for r in previous)<min(r["date"] for r in current)
    year, = {int(r["year"]) for r in current}
    assert {int(r["year"]) for r in previous}=={year-1}
    assert len({r["game_id"] for r in previous+current})==len(previous)+len(current)
    hits = sum(int(r["total"]>=7) for r in previous)
    return dict(through=max(r["date"] for r in previous),prior_games=len(previous),
                prior_overs=hits,rate=hits/len(previous))


def inputs():
    local(HERE/"../../decisions/2026-12-29-nhl-count-frequency-protocol.md",PLAN)
    games = ranking.inputs()
    assert table(games).encode()==local(HERE/"count_ranking_games.csv",LEDGER)
    raw = records(local(HERE/"structural_anchor_games.csv",anchor_season.GAMES))
    original = {r["game_id"]:r for r in raw if r["market"]=="OU"}
    rates = ranking.tie.inputs()
    totals,_ = ranking.tie.outcomes(rates)
    official = [dict(r,total=int(t)) for r,t in zip(rates,totals,strict=True)]
    assert len(original)==len(games)==2798 and len(official)==4198
    for year,n in (("2024",1400),("2025",1398)):
        sample = [r for r in games if r["year"]==year]
        current = [r for r in official if r["year"]==year]
        ref = prior([r for r in official if int(r["year"])==int(year)-1],current)
        assert len(sample)==len(current)==n and ref["prior_games"]==1400
        for r,o in zip(sample,current,strict=True):
            a = original[r["game_id"]]
            assert all(r[k]==o[k] for k in ("game_id","date","year","week","total","phase"))
            assert all(r[k]==a[k] for k in ("date","year","week"))
            assert int(a["observed"])==r["observed"]==int(o["total"]>=7)
            assert a["role"]==ROLES[year] and int(a["fit_through"])==int(year)-1
            assert float(a["anchor"])==r["anchor"] and abs(float(a["rate"])-ref["rate"])<=5.01e-11
        yield year,sample,ref


def blocks(delta,weeks):
    mean = delta.mean()
    omitted = {w:delta[weeks!=w].mean() for w in sorted(set(weeks))}
    assert len(omitted)>1
    vals = np.array(list(omitted.values()))
    stats = clustered(delta,weeks)
    assert stats["omit_min"]==vals.min() and stats["omit_max"]==vals.max()
    return omitted,dict(omit_min=vals.min(),omit_max=vals.max(),reversals=sum(vals*mean<0),
                        ties=sum(vals==0)),stats


def contributions(delta,phase):
    assert set(phase)=={"R","P"} and len(delta)==len(phase)
    parts = []
    for k in ("R","P"):
        d = delta[phase==k]
        parts.append(dict(phase=k,phase_games=len(d),mean=d.mean(),contribution=d.sum()/len(delta)))
    assert abs(sum(a["contribution"] for a in parts)-delta.mean())<1e-13
    return parts


def adjust(scores):
    family = [r for r in scores if r["year"]=="2025" and r["model"]!="anchor"]
    assert len(family)==len({(r["model"],r["metric"]) for r in family})==8
    adj = holm({i:r["p_raw"] if r["p_raw"] is not None else 1. for i,r in enumerate(family)})
    for i,r in enumerate(family):
        if r["p_raw"] is not None:
            r["holm"] = adj[i]


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    out = dict(summary=[],scores=[],weeks=[],phases=[])
    for year,rows,ref in inputs():
        y,week,phase = [np.array([r[k] for r in rows]) for k in ("observed","week","phase")]
        assert len(set(week))==38-(year=="2025") and sum(phase=="R")==1312
        for model in ranking.MODELS:
            key = dict(year=year,role=ROLES[year],model=model,games=len(rows),weeks=len(set(week)))
            summary,metrics = comparison(np.array([r[model] for r in rows]),y,ref["rate"])
            out["summary"].append(dict(**key,**ref,**summary))
            for metric,(pred,base) in metrics.items():
                label = dict(**key,metric=metric)
                delta = pred-base
                drops,ranges,stats = blocks(delta,week)
                test = year=="2025" and model!="anchor"
                ci = {k:stats.get(k) if test else None for k in ("low","high","p_raw")}
                out["scores"].append(dict(**label,score=pred.mean(),baseline=base.mean(),
                                          delta=delta.mean(),**ranges,**ci,holm=None))
                out["weeks"].extend(dict(**label,omit=w,kept=sum(week!=w),delta=d) for w,d in drops.items())
                out["phases"].extend(dict(**label,**part) for part in contributions(delta,phase))
    adjust(out["scores"])
    assert [len(rows) for rows in out.values()]==[10,20,750,40]
    return out


if __name__=="__main__":
    for name,rows in run().items():
        body = table(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("count_frequency_"+name,body)
