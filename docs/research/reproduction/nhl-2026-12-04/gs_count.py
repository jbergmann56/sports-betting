"""Predeclared NHL Grand Salami full distribution study. No prices or native forecasts."""
from collections import defaultdict
from functools import reduce
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.stats import poisson
from threadpoolctl import threadpool_limits

from count_forward import HERE, clustered, holm, local, table
from count_recency import inputs
from count_tie import distribution

PROTOCOL = "2f79351bca9201928d18117b45707ab015f8e1ddd44254aa839eabc55ff2903e"
MODELS = ("poisson","tie","empirical")
PAIRS = (("tie","poisson"),("empirical","poisson"),("tie","empirical"))


def history(rows, goals, year):
    ids = [i for i,r in enumerate(rows) if r["year"]==year-1]
    assert len(ids)==1400 and len({rows[i]["game_id"] for i in ids})==1400
    assert max(rows[i]["date"] for i in ids)<min(r["date"] for r in rows if r["year"]==year)
    counts = np.bincount(goals[ids])
    assert counts[0]==0
    return counts/len(ids)


def moments(p):
    k = np.arange(p.shape[-1],dtype=float)
    mu = (p*k).sum(axis=-1)
    return mu,(p*(k-np.expand_dims(mu,-1))**2).sum(axis=-1)


def aggregate(parts, tail, rate=None):
    """Direct coefficients checked independently by zero-padded polynomial multiplication."""
    n = len(parts)
    assert 1<=n<=16 and 0<=tail<1e-12 and (parts>=0).all()
    assert np.max(np.abs(parts.sum(axis=1)-1))<1e-12
    size = n*(parts.shape[1]-1)+1
    length = 1<<(size-1).bit_length()
    spectrum = np.fft.rfft(parts,n=length,axis=1).prod(axis=0)
    check = np.fft.irfft(spectrum,n=length)[:size]
    if rate is None:
        p = reduce(np.convolve,parts)
    else:
        p = poisson.pmf(np.arange(size),rate)
        assert poisson.sf(size-1,rate)<1e-12
    assert np.max(abs(check-p))<1e-12
    assert np.min(p)>=0 and abs(p.sum()-1)<1e-12
    mu,var = moments(p)
    m,v = moments(parts)
    assert abs(mu-m.sum())<1e-9 and abs(var-v.sum())<1e-9
    if rate is not None:
        assert abs(mu-rate)+abs(var-rate)<1e-9
    return p


def score(p, actual):
    mu,var = moments(p)
    # Keep the score defined even for observations outside empirical support.
    cdf = np.cumsum(p)
    lo,hi = np.searchsorted(cdf,[.05,.95])
    rps = np.sum((cdf-(np.arange(len(p))>=actual))**2)+max(0,actual-len(p))
    return dict(mean=mu,variance=var,odd=p[1::2].sum(),lo=int(lo),hi=int(hi),
                rps=rps,error=mu-actual,squared=(mu-actual)**2)


def project(rows, goals):
    assert len(rows)==len(goals)==len({r["game_id"] for r in rows})==4198
    prior = {year:history(rows,goals,year) for year in (2024,2025)}
    by_date = defaultdict(list)
    for i,r in enumerate(rows):
        if r["year"] in prior:
            by_date[r["date"]].append(i)
    assert len(by_date)==456 and sum(map(len,by_date.values()))==2798
    means = np.array([r["EXP_mean"] for r in rows])
    reg,_,tie = distribution(means)
    assert max(abs(reg-np.array([r["EXP_reg"] for r in rows])))<1e-12
    independent = poisson.pmf(np.arange(81),means[:,None])
    tails = poisson.sf(79,reg)+poisson.sf(80,means)
    result = []
    for day,idx in sorted(by_date.items()):
        (year,role,week), = {(rows[i]["year"],rows[i]["role"],rows[i]["week"]) for i in idx}
        phases = {rows[i]["phase"] for i in idx}
        n = len(idx)
        y = int(goals[idx].sum())
        m = means[idx].sum()
        residual = (m-y)**2-np.sum((means[idx]-goals[idx])**2)
        tail = tails[idx].sum()
        r = dict(date=day,year=year,role=role,week=week,phase=next(iter(phases)) if len(phases)==1 else "mixed",
                 games=n,size="1-3" if n<=3 else "4-7" if n<=7 else "8+",
                 game_ids="|".join(str(rows[i]["game_id"]) for i in idx),goals=y,
                 prior_year=year-1,cross_error=residual,tail_bound=tail)
        arrays = (aggregate(independent[idx],tail,m),aggregate(tie[idx],tail),
                  aggregate(np.tile(prior[year],(n,1)),0.))
        for key,p in zip(MODELS,arrays,strict=True):
            r.update({key+"_"+k:v for k,v in score(p,y).items()})
        assert abs(r["tie_mean"]-m)<1e-9
        result.append(r)
    return result


def evaluate(rows):
    groups = defaultdict(list)
    for r in rows:
        for label in ("all",str(r["year"]),r["phase"],r["size"]):
            groups[label].append(r)
    metrics,tests = [],[]
    for label,group in groups.items():
        def column(k):
            return np.array([r[k] for r in group])
        y = column("goals")
        g = len(set(column("week")))
        for name in MODELS:
            lo,hi = column(name+"_lo"),column(name+"_hi")
            metrics.append(dict(group=label,model=name,dates=len(group),games=column("games").sum(),
                weeks=g,fragile=g<12,actual=y.mean(),odd_actual=(y%2).mean(),cross_error=column("cross_error").mean(),
                coverage=((lo<=y)&(y<=hi)).mean(),below=int((y<lo).sum()),above=int((y>hi).sum()),
                width=(hi-lo).mean(),**{f:column(name+"_"+f).mean()
                for f in ("mean","variance","odd","error","squared","rps")}))
    weeks = np.array([r["week"] for r in rows])
    for a,b in PAIRS:
        diff = np.array([r[a+"_rps"]-r[b+"_rps"] for r in rows])
        info = clustered(diff,weeks)
        tests.append(dict(pair=a+"-"+b,dates=len(rows),weeks=len(set(weeks)),fragile=len(set(weeks))<12,
            mean=diff.mean(),**{k:info.get(k) for k in ("low","high","omit_min","omit_max","p_raw")}))
    adjusted = holm({r["pair"]:1. if r["p_raw"] is None else r["p_raw"] for r in tests})
    for r in tests:
        r["holm"] = adjusted[r["pair"]] if r["p_raw"] is not None else None
    return metrics,tests


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-gs-count-protocol.md",PROTOCOL)
    with threadpool_limits(limits=1):
        rows,goals,_ = inputs(root)
        results = project(rows,goals)
        metrics,tests = evaluate(results)
    return dict(dates=table(results),metrics=table(metrics),tests=table(tests))


if __name__=="__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        path = HERE/f"gs_count_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
