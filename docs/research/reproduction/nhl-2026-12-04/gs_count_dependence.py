"""Historical NHL slate error decomposition. Do not use for portfolio sizing."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

import gs_count as base
import gs_count_clock as clock
from count_forward import HERE, clustered, holm, local, table

PROTOCOL = "159ea61dc8addcb8ed5c2e06c4d2cad08a6d67454abf41ca3f3bf71d3c67beb7"
PINS = dict(dates=clock.DATES,
    metrics="e934b8546052c2d3344c7277c469f97185ffbaf0f07759e3d5944b845d314b58",
    tests="8a701fa34f205a9a7e08205e28602bcc5e00e8603cdfbd7e372004dc3ce6edfc",
    clock="71c6e05af3053ee550d9319ef1a4d2cf3935551dcfb6871d52c49f9189a788f1",
    reports="54910d017c34b3b0835cd3f8e9cc1600105dd75f388646d8b7a8232bba6f5f6a")
FIELDS = ("bias","aggregate","individual","cross")


def reproduce(root):
    local(HERE/"../../decisions/2026-12-29-nhl-gs-count-dependence-protocol.md",PROTOCOL)
    local(HERE/"../../decisions/2026-12-29-nhl-gs-count-protocol.md",base.PROTOCOL)
    games,y,_ = base.inputs(root)
    dates = base.project(games,y)
    metrics,tests = base.evaluate(dates)
    checks,reports = clock.audit(lambda r: clock.end_report(root/"NHL_GS_COUNT_CLOCK_20261229",r))
    for key,rows in zip(PINS,(dates,metrics,tests,checks,reports),strict=True):
        assert table(rows).encode()==local(HERE/f"gs_count_{key}.csv",PINS[key])
    return games,y,dates


def prior_errors(games, errors):
    offsets = {}
    for year in (2024,2025):
        idx = [i for i,g in enumerate(games) if g["year"]==year-1]
        assert len(idx)==1400 and len({games[i]["game_id"] for i in idx})==1400
        assert max(games[i]["date"] for i in idx)<min(g["date"] for g in games if g["year"]==year)
        offsets[year] = fsum(errors[i] for i in idx)/len(idx)
    return offsets


def decompose(e,v):
    assert len(e)>0 and len(e)==len(v) and np.all(np.isfinite(e)) and np.all(np.isfinite(v)) and np.all(v>0)
    total = fsum(v)
    bias = fsum(e)
    square = fsum(x*x for x in e)
    individual = square/total-1
    aggregate = bias*bias/total-1
    cross = (bias*bias-square)/total
    pairs = fsum(2*x*y for x,y in combinations(e,2))/total
    assert abs(pairs-cross)<1e-11 and abs(aggregate-individual-pairs)<1e-11
    return dict(bias=bias,aggregate=aggregate,individual=individual,cross=cross)


def project(games,y,dates):
    ids = {g["game_id"]:i for i,g in enumerate(games)}
    assert len(ids)==len(games)==len(y)==4198 and len(dates)==456
    means = np.array([g["EXP_mean"] for g in games])
    _,_,pmf = base.distribution(means)
    mu,var = base.moments(pmf)
    assert np.max(abs(mu-means))<1e-10
    errors = means-y
    prior = prior_errors(games,errors)
    result,seen = [],set()
    for d in dates:
        idx = [ids[k] for k in d["game_ids"].split("|")]
        assert len(idx)==len(set(idx))==d["games"] and not seen.intersection(idx)
        seen.update(idx)
        assert all(all(games[i][f]==d[f] for f in ("year","week","date","role","phase")) for i in idx)
        v = var[idx]
        off = prior[d["year"]]
        raw = decompose(errors[idx],v)
        centered = decompose(errors[idx]-off,v)
        assert abs(fsum(v)-d["tie_variance"])<1e-9 and abs(raw["bias"]-d["tie_error"])<1e-9
        assert abs(raw["cross"]*fsum(v)-d["cross_error"])<1e-9
        result.append(dict(**{k:d[k] for k in ("date","year","week","phase","role","size","games")},
                           variance=fsum(v),prior_offset=off,**raw,**{"prior_"+k:x for k,x in centered.items()}))
    assert seen=={i for i,g in enumerate(games) if g["year"]>=2024} and len(seen)==2798
    return result


def evaluate(rows):
    groups = defaultdict(list)
    for row in rows:
        for key in ("all",str(row["year"]),row["phase"],row["size"]):
            groups[key].append(row)
    summary,tests = [],[]
    for key,part in groups.items():
        weeks = np.array([d["week"] for d in part])
        g = len(set(weeks))
        for name in FIELDS:
            raw,prior = (np.array([d[p+name] for d in part]) for p in ("","prior_"))
            info = dict(group=key,measure=name,dates=len(part),weeks=g,fragile=g<12,mean=raw.mean())
            summary.append(dict(**info,prior_mean=prior.mean(),sign_change=bool(raw.mean()*prior.mean()<0)))
            if key=="all":
                stats = clustered(raw,weeks)
                tests.append(dict(**info,**{k:stats.get(k) for k in ("low","high","omit_min","omit_max","p_raw")}))
    assert len(tests)==4
    adjusted = holm({r["measure"]:1. if r["p_raw"] is None else r["p_raw"] for r in tests})
    for r in tests:
        r["holm"] = adjusted[r["measure"]] if r["p_raw"] is not None else None
    return summary,tests


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    with threadpool_limits(limits=1):
        dates = project(*reproduce(root))
        summary,tests = evaluate(dates)
    return dict(dates=table(dates),summary=table(summary),tests=table(tests))


if __name__=="__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        path = HERE/f"gs_count_dependence_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
