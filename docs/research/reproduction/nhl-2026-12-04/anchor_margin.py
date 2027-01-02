"""Sensitivity of fixed seasonal comparisons to the two-sided market reference."""
from collections import Counter
from hashlib import sha256
import sys

import numpy as np

import anchor_market as am
import price_origin as origin
from slate_composition import write_once

PLAN = "bac0b125a2039b81cb134406326dd0b2cd75e9b63e915a1fb36c61e4015ba7d2"
LEDGER = "0b751b5a6031c56886ed063b97435b0f1196de11a1f2a1de1dd5434968b0d0de"
PINS = dict(pairs="79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419",
            summary="0171c6d02940e52b9850235f5dbe2137d0a0e2851df7237b4985feb16f270f78",
            bands="716a18b322980239b73bdeb196ca8b447e19a51425338da13614aa87496be565",
            tests="705dc346675a16c34700bb15ae482b6afa948550c0576244efacd487ed282555")
METHODS = ("proportional","additive","power")
STATS = ("low","high","omit_min","omit_max","p_raw")


def references(a,b):
    assert 0<a<1 and 0<b<1
    total = a+b
    # Strictly decreasing on k>0, with limits 2 and 0.
    a,b = float(a),float(b)
    lo,hi = 0.,1.
    while a**hi+b**hi>1:
        hi *= 2
        assert np.isfinite(hi)
    for _ in range(80):
        k = (lo+hi)/2
        if a**k+b**k>1:
            lo = k
        else:
            hi = k
    k = (lo+hi)/2
    p = (a/float(total),a-(float(total)-1)/2,a**k)
    q = (b/float(total),b-(float(total)-1)/2,b**k)
    assert k>0 and all(0<x<1 for x in p+q)
    residual = max(abs(x+y-1) for x,y in zip(p,q))
    assert residual<=1e-12
    return dict(zip(METHODS,p),exponent=k,residual=residual)


def match(r,s):
    assert all(r[k]==s[k] for k in ("game_id","date","away","home","market","market_id","side"))
    for a,b in (("capture_utc","capture"),("event_id","event"),("response_sha256","response"),
                ("price_id","quote"),("other_price_id","other_quote"),("outcome_id","outcome"),
                ("other_outcome_id","other_outcome")):
        assert r[a]==s[b]
    assert s["edition"]=="selected" and r["forecast_issuance"]==s["forecast_receipt"]=="UNVERIFIED"
    assert r["replay"]==s["replay"]=="BLOCKED" and r["observed"] in ("0","1")
    terms = origin.orient(*(r[k] for k in ("market","side","other","american","other_american",
                                          "handicap","other_handicap")))
    assert origin.wd.joined(terms)==s["ordered_terms"]
    a,b = (am.reference.implied(r[k]) for k in ("american","other_american"))
    values = references(a,b)
    assert float(a/(a+b))==float(r["market_fair"])
    values["proportional"] = float(r["market_fair"])
    return dict(**r,overround=float(a+b-1),**values)


def inputs():
    am.local(am.HERE/"../../decisions/2026-12-29-nhl-anchor-margin-protocol.md",PLAN)
    original = {k:am.local(am.HERE/f"anchor_market_{k}.csv",v) for k,v in PINS.items()}
    data = am.records(original["pairs"])
    assert len(am.index(data))==326 and len({r["game_id"] for r in data})==174
    for name,rows in zip(("summary","bands","tests"),am.analyze(data)):
        assert am.table(rows).encode()==original[name]
    prices = am.records(am.local(am.HERE/"price_origin_ledger.csv",LEDGER))
    selected = am.index([s for s in prices if s["edition"]=="selected"])
    return [match(r,selected[r["game_id"],r["market"]]) for r in data],am.records(original["tests"])


def adjust(rows):
    tests = [r for r in rows if r["year"]==2025]
    assert Counter((r["market"],r["model"],r["method"]) for r in tests)=={
        (m,n,k):1 for m in am.GROUPS[2025] for n in am.anchor_season.NAMES.values() for k in METHODS}
    corrected = am.holm({i:r["p_raw"] if r["p_raw"] is not None else 1. for i,r in enumerate(tests)})
    for i,r in enumerate(tests):
        if r["p_raw"] is not None:
            r["holm27"] = corrected[i]


def analyze(rows,prior):
    summary,comparisons = [],[]
    for year,markets in am.GROUPS.items():
        for market,g in markets.items():
            sample = [r for r in rows if int(r["year"])==year and r["market"]==market]
            assert len(sample)==len(am.index(sample))==am.reference.COUNTS[year][market]
            block = np.array([r["block"] for r in sample])
            assert len(set(block))==g
            def col(k):
                return np.array([float(r[k]) for r in sample])
            y,base = col("observed"),col("proportional")
            def loss(p):
                return -np.log(np.where(y==1,p,1-p))
            for method in METHODS:
                common = dict(year=year,market=market,method=method,games=len(sample),groups=g)
                p = col(method)
                shift = 100*(p-base)
                summary.append(dict(**common,shift_pp=shift.mean(),abs_pp=abs(shift).mean(),
                    max_pp=max(abs(shift)),observed=y.mean(),predicted=p.mean(),
                    bias=(p-y).mean(),log_loss=loss(p).mean(),brier=np.mean((p-y)**2)))
                for key,name in am.anchor_season.NAMES.items():
                    model = loss(col(key))
                    delta = model-loss(p)
                    original = (model-loss(base)).mean()
                    stats = am.clustered(delta,block) if year==2025 else {}
                    result = dict(**common,model=name,model_loss=model.mean(),market_loss=loss(p).mean(),
                        mean=delta.mean(),original=original,reversal=original*delta.mean()<0,
                        **{k:stats.get(k) for k in STATS},holm27=None)
                    if year==2025 and method=="proportional":
                        old, = [r for r in prior if r["market"]==market and r["model"]==name]
                        assert all(result[k]==float(old[k]) for k in ("mean",)+STATS)
                    comparisons.append(result)
    assert len(summary)==18 and len(comparisons)==54
    adjust(comparisons)
    return dict(pairs=rows,summary=summary,comparisons=comparisons)


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    with am.threadpool_limits(limits=1):
        return analyze(*inputs())


if __name__=="__main__":
    for suffix,rows in run().items():
        body = am.table(rows)
        print(suffix,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("anchor_margin_"+suffix,body)
