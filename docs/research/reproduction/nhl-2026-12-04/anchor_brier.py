"""Full-season NHL Brier score components with fixed bands and week omissions."""
from bisect import bisect_right
from hashlib import sha256
from math import fsum, sqrt
import sys

from anchor_season import NAMES
from count_forward import HERE, local, records, table
from november_linkage import write_once

PLAN = "5a90c965cbd69c2087f750b0ab2d66fafb5cd641ab3d55d45df4fcb2a56bfb0b"
GAMES = "d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d"
SUMMARY = "5186c9f571e8fce06d7c2af989df0c8abba4a6ff6575ef55135753869c9a89c1"
CUTS = tuple(i/10 for i in range(1,10))
METRICS = ("brier","uncertainty","resolution","reliability","remainder","bias","bias_sq",
           "excess_reliability","forecast_sd")


def band(p):
    assert 0<=p<=1
    return bisect_right(CUTS,p)


def decompose(rows):
    n = len(rows)
    assert n
    bins = [[] for _ in range(10)]
    for p,y,w in rows:
        assert y in (0,1) and w
        bins[band(p)].append((p,y,w))
    avg = fsum(p for p,_,_ in rows)/n
    rate = fsum(y for _,y,_ in rows)/n
    unc = rate*(1-rate)
    bias = avg-rate
    sd = sqrt(fsum((p-avg)**2 for p,_,_ in rows)/n)
    score = fsum((p-y)**2 for p,y,_ in rows)/n
    detail = []
    for i,group in enumerate(bins):
        size = len(group)
        pbar = fsum(p for p,_,_ in group)/size if size else None
        ybar = fsum(y for _,y,_ in group)/size if size else None
        var = fsum((p-pbar)**2 for p,_,_ in group)/size if size else None
        cov = fsum((p-pbar)*(y-ybar) for p,y,_ in group)/size if size else None
        detail.append(dict(lower=i/10,upper=(i+1)/10,upper_inclusive=i==9,
                           games=size,weeks=len({w for _,_,w in group}),predicted=pbar,observed=ybar,
                           bias=pbar-ybar if size else None,variance=var,covariance=cov))
    occupied = [x for x in detail if x["games"]]
    resolution = fsum(x["games"]*(x["observed"]-rate)**2 for x in occupied)/n
    rel = fsum(x["games"]*x["bias"]**2 for x in occupied)/n
    rem = fsum(x["games"]*(x["variance"]-2*x["covariance"]) for x in occupied)/n
    residual = score-(unc-resolution+rel+rem)
    assert abs(residual)<1e-12 and rel-bias**2>=-1e-14
    assert sum(x["games"] for x in detail)==n
    return dict(games=n,weeks=len({w for _,_,w in rows}),occupied=len(occupied),predicted=avg,
                observed=rate,brier=score,uncertainty=unc,resolution=resolution,reliability=rel,
                remainder=rem,bias=bias,bias_sq=bias**2,excess_reliability=rel-bias**2,
                forecast_sd=sd,residual=residual),detail


def delta(a,b):
    assert all(a[k]==b[k] for k in ("games","weeks","observed","uncertainty"))
    d = {k:a[k]-b[k] for k in METRICS}
    assert abs(d["brier"]+d["resolution"]-d["reliability"]-d["remainder"])<1e-12
    return d


def ranges(base,alternates):
    result = {}
    for k in METRICS:
        v = [x[k] for x in alternates]
        result.update({k:base[k],"min_"+k:min(v),"max_"+k:max(v),
                       "reversals_"+k:sum(x*base[k]<0 for x in v),"ties_"+k:v.count(0.)})
    return result


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-anchor-brier-protocol.md",PLAN)
    data = records(local(HERE/"anchor_season_games.csv",GAMES))
    parent = records(local(HERE/"anchor_season_summary.csv",SUMMARY))
    assert len(data)==len({(r["game_id"],r["market"]) for r in data})==8394 and len(parent)==18
    bands,summary,omissions,differences,checks = [],[],[],[],[]
    for year,n,g in (("2024",1400,38),("2025",1398,37)):
        for market in ("ML","PL","OU"):
            sample = [r for r in data if r["year"]==year and r["market"]==market]
            weeks = sorted({r["week"] for r in sample})
            assert len(sample)==n and len(weeks)==g
            fixed = {}
            for name,label in NAMES.items():
                base = dict(year=year,market=market,model=label)
                original, = [r for r in parent if all(r[k]==x for k,x in base.items())]
                raw = [(float(r[name]),int(r["observed"]),r["week"]) for r in sample]
                full,detail = decompose(raw)
                assert all(abs(full[k]-float(original[k]))<1e-12 for k in
                           ("games","weeks","predicted","observed","bias","brier"))
                summary.append(dict(**base,**full))
                bands.extend(dict(**base,**r) for r in detail)
                dropped = {}
                for w in weeks:
                    part = decompose([r for r in raw if r[2]!=w])[0]
                    assert part["weeks"]==g-1
                    dropped[w] = part
                    omissions.append(dict(**base,omitted=w,**part))
                fixed[name] = full,dropped
                checks.append(dict(**base,comparison="level",weeks=g,**ranges(full,dropped.values())))
            anchor,other = fixed["anchor"]
            for name in ("prior","update"):
                full,dropped = fixed[name]
                base = dict(year=year,market=market,model=NAMES[name])
                diff = delta(full,anchor)
                paired = []
                for w in weeks:
                    change = delta(dropped[w],other[w])
                    paired.append(change)
                    differences.append(dict(**base,omitted=w,games=dropped[w]["games"],**change))
                checks.append(dict(**base,comparison="minus_anchor",weeks=g,**ranges(diff,paired)))
    assert tuple(map(len,(bands,summary,omissions,differences,checks)))==(180,18,675,450,30)
    return dict(bands=bands,summary=summary,omissions=omissions,differences=differences,ranges=checks)


if __name__=="__main__":
    for name,rows in run().items():
        body = table(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("anchor_brier_"+name,body)
