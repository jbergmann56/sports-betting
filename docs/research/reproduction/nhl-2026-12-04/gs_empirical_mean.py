"""Predeclared NHL-GS-EMP-MEAN-v1. Historical count distributions only."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq
from scipy.special import softmax
from threadpoolctl import threadpool_limits

import gs_count as base
from gs_count_dependence import reproduce
from count_forward import HERE, clustered, holm, local, table

PROTOCOL = "85d455af8cdf45b9137b719d446860492d4e7125ed0c5b9ba13025a48c8331c9"


def tilt(p,mean):
    p = np.asarray(p,dtype=float)
    if (p.ndim!=1 or not np.isfinite(p).all() or np.any(p<0) or abs(p.sum()-1)>1e-12):
        raise ValueError("Invalid input frequencies")
    x = np.flatnonzero(p)
    if not x[0]<mean<x[-1]:
        raise ValueError("Mean must be inside support")
    logp = np.log(p[x])
    def residual(b):
        return x@softmax(logp+b*x)-mean
    span = 1.
    while residual(-span)>0 or residual(span)<0:
        span *= 2
        if span>1024:
            raise ArithmeticError("No finite bracket")
    b = brentq(residual,-span,span,xtol=1e-14)
    q = np.zeros_like(p)
    q[x] = softmax(logp+b*x)
    assert np.isfinite(b) and (q[x]>0).all() and abs(q.sum()-1)<1e-12
    assert abs(np.arange(len(q))@q-mean)<1e-10
    assert np.max(abs(np.diff(np.log(q[x]/p[x]))/np.diff(x)-b))<1e-10
    return b,q


def project(games,y,slates):
    prior = {yr:base.history(games,y,yr) for yr in (2024,2025)}
    ids = {g["game_id"]:g for g in games if g["year"] in prior}
    assert len(ids)==2798 and len(slates)==456
    rows,fits = [],[]
    for day in slates:
        yr = day["year"]
        parts = []
        for gid in day["game_ids"].split("|"):
            g = ids.pop(gid)
            assert all(day[k]==g[k] for k in ("year","date","role","phase","week"))
            m = float(g["EXP_mean"])
            b,q = tilt(prior[yr],m)
            parts.append(q)
            fits.append(dict(game_id=gid,date=g["date"],year=yr,prior_year=yr-1,mean=m,
                             slope=b,variance=base.moments(q)[1],probabilities="|".join(map(str,q))))
        assert len(parts)==day["games"]
        pmf = base.aggregate(np.stack(parts),0.)
        scores = base.score(pmf,day["goals"])
        assert abs(scores["mean"]-day["tie_mean"])<1e-9
        row = {k:day[k] for k in ("date","year","role","week","phase","size","games","goals")}
        row.update(scores)
        for key in base.MODELS:
            row[key+"_rps"] = day[key+"_rps"]
        rows.append(row)
    assert not ids
    return fits,rows


def evaluate(rows):
    groups = defaultdict(list)
    for r in rows:
        for label in ("all",str(r["year"]),r["phase"],r["size"]):
            groups[label].append(r)
    summary,tests = [],[]
    for label,part in groups.items():
        def col(k):
            return np.array([r[k] for r in part])
        y,lo,hi = col("goals"),col("lo"),col("hi")
        weeks = col("week")
        g = len(set(weeks))
        stats = dict(group=label,dates=len(y),games=col("games").sum(),weeks=g,fragile=g<12,
                     actual=y.mean(),odd_actual=(y%2).mean(),coverage=((lo<=y)&(y<=hi)).mean(),
                     width=(hi-lo).mean(),below=int((y<lo).sum()),above=int((y>hi).sum()))
        for k in ("mean","variance","error","squared","odd","rps"):
            stats[k] = col(k).mean()
        for k in ("tie","poisson","empirical"):
            delta = col("rps")-col(k+"_rps")
            stats["vs_"+k] = delta.mean()
            if label=="all":
                info = clustered(delta,weeks)
                tests.append(dict(baseline=k,dates=len(y),weeks=g,fragile=g<12,mean=delta.mean(),
                    **{f:info.get(f) for f in ("low","high","omit_min","omit_max","p_raw")}))
        summary.append(stats)
    assert len(tests)==3 and len(summary)==8
    adjusted = holm({r["baseline"]:1. if r["p_raw"] is None else r["p_raw"] for r in tests})
    for r in tests:
        r["holm"] = adjusted[r["baseline"]] if r["p_raw"] is not None else None
    return summary,tests


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-gs-empirical-mean-protocol.md",PROTOCOL)
    with threadpool_limits(limits=1):
        fits,dates = project(*reproduce(root))
        summary,tests = evaluate(dates)
    return dict(games=table(fits),dates=table(dates),summary=table(summary),tests=table(tests))


if __name__=="__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        path = HERE/f"gs_empirical_mean_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
