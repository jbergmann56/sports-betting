"""Plan A, retrospective 6.0 totals. Symmetric accounting, no fitted parameters."""
import json
from math import fsum, log
from pathlib import Path
from random import Random
from statistics import fmean

import nhl_plan_a_reliability_20261220 as prior

LOCK = "e39891247dd6b68f185ea882bd0bdffce11e32f4951af38e6c19bb4dd2434bc5"
READER = "4e626ea08c6f771d28b3a085336ef2fae477d173147d2b6bb5bf854143f2bcc5"
MODELS = (prior.DAY, "Week 8 Structural", "V15 Conditional Count")
SEED = 20261219


def factors(p):
    prior.require(len(p)==3 and min(p)>0 and abs(fsum(p)-1)<1e-12,"invalid 6.0 triplet")
    return p[1],p[0]/(1-p[1])


def metrics(push, direction, y):
    p = ((1-push)*direction,push,(1-push)*(1-direction))
    return dict(over=p[0],brier=fsum((q-int(k==y))**2 for k,q in enumerate(p)),log_loss=-log(p[y]))


def decompose(base,alt,y):
    prior.require(y in (0,1,2),"outcome")
    a,b = factors(base)
    c,d = factors(alt)
    start,stop = metrics(a,b,y),metrics(c,d,y)
    push_first,side_first = metrics(c,b,y),metrics(a,d,y)
    out = {}
    for k in start:
        direct = stop[k]-start[k]
        push = ((push_first[k]-start[k])+(stop[k]-side_first[k]))/2
        side = ((side_first[k]-start[k])+(stop[k]-push_first[k]))/2
        prior.require(abs(push+side-direct)<1e-12,"sum")
        out[k] = (direct,push,side)
    prior.require(abs(out["over"][1]-(a-c)*(b+d)/2)<1e-12,"push identity")
    prior.require(abs(out["over"][2]-(d-b)*(1-(a+c)/2))<1e-12,"direction identity")
    return out


def summarize(blocks):
    dates = sorted(blocks)
    rng = Random(SEED)
    draws = [rng.choices(dates,k=len(dates)) for _ in range(10000)]
    result = {}
    for k in ("over","brier","log_loss"):
        result[k] = {}
        for i,name in enumerate(("delta","push","direction")):
            totals = {d:fsum(r[k][i] for r in blocks[d]) for d in dates}
            def pooled(sample):
                return fsum(totals[d] for d in sample)/sum(len(blocks[d]) for d in sample)
            dist = sorted(pooled(sample) for sample in draws)
            omit = [pooled([d for d in dates if d!=skip]) for skip in dates]
            result[k][name] = dict(mean=pooled(dates), nominal95=[dist[249],dist[9749]],
                                   omit_range=[min(omit),max(omit)])
    return result


def analyze(private,results):
    root = Path(results)
    prior.checked(Path(prior.__file__).read_bytes(),READER)
    lock = json.loads(prior.checked((root/"2026-12-20-nhl-plan-a-vintage.json").read_bytes(),LOCK))
    panel,_,meta = prior.forecasts(Path(private),root)
    prior.require(all(meta[k]==lock[k] for k in meta),"panel or chronology")
    keys = sorted((d,g) for (d,g,t),(line,p,y) in panel.items() if t=="OU "+prior.DAY and line==6)
    dates = sorted(set(d for d,g in keys))
    labels = [panel[d,g,"OU "+prior.DAY][2] for d,g in keys]
    counts = [labels.count(i) for i in range(3)]
    prior.require(counts==[19,5,12] and len(dates)==11,"population")
    out = dict(**meta, reader_sha256=READER, vintage_sha256=LOCK, counts_over_push_under=counts,
               games_by_date={d:sum(day==d for day,g in keys) for d in dates},
               method="Mean of two substitution orders. Paired date bootstrap, 10000 draws, ranks 250 and 9750",
               seed=SEED, classification="retrospective fixed 6.0 line only",models={})
    for name in MODELS:
        rows = [panel[d,g,"OU "+name] for d,g in keys]
        prior.require(all(l==6 and y==z for (l,p,y),z in zip(rows,labels)),"contract or label")
        absolute = [metrics(*factors(p),y) for _,p,y in rows]
        stats = {k:fmean(row[k] for row in absolute) for k in absolute[0]}
        stats["mean_push"] = fmean(p[1] for _,p,y in rows)
        if name!=prior.DAY:
            blocks = {d:[] for d in dates}
            for (d,g),(_,p,y) in zip(keys,rows):
                blocks[d].append(decompose(panel[d,g,"OU "+prior.DAY][1],p,y))
            paired = summarize(blocks)
            ref = lock["lines"]["6.0"][name]["forecast_only_including_pushes"]["raw"]
            prior.require(abs(paired["over"]["delta"]["mean"]-ref)<1e-12,"prior raw delta")
            for k in paired:
                prior.require(abs(paired[k]["delta"]["mean"]-stats[k]+out["models"][prior.DAY][k])<1e-12,
                              "reconciliation")
            stats["vs_day0"] = paired
        out["models"][name] = stats
    return out
