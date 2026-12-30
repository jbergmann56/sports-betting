"""Week-cluster intervals for historical within-date Brier contributions."""
from collections import defaultdict
from functools import lru_cache
from math import fsum, isfinite, sqrt
import sys

from scipy.stats import t
import count_market_coverage as parent
from count_forward import HERE, local, records, table
from november_linkage import write_once

PLAN = "7f5c78691e9587c3d2c73b24326cc1468157861acb8a6ac81dbba48c73cfc444"
PINS = {
    "scores":"d78c609c5e97a783a380bb2ea37d3241fc0b8978e5e6aafe39fd4d72871f5cbf",
    "ranges":"c159083a9c8a6950bddab6e16d7b4cae8a0ecb0e29b418f6507f2ab9d8e1a2cb",
    "bridge":"5054009263a5422c4d818292b1c2c201f1c169a59cda4f630f713213a5989241",
}
PAIRED = {"STRUCT_ONE_MINUS_EXP":("STRUCT_ONE","STRUCT_EXP"),
          "TIE_ONE_MINUS_EXP":("TIE_ONE","TIE_EXP")}
FAMILY = 24


def contrasts(deltas):
    return {**deltas,**{k:deltas[a]-deltas[b] for k,(a,b) in PAIRED.items()}}


def contributions(rows):
    assert rows and len({r["date"] for r in rows})==1
    assert len({r["week"] for r in rows})==1
    assert len({r["game_id"] for r in rows})==len(rows)
    means = {k:fsum(r[k] for r in rows)/len(rows) for k in parent.MODELS}
    for r in rows:
        y = r["observed"]
        assert y in (0,1) and all(0<r[k]<1 for k in means)
        v = contrasts({k:(r[k]-y)**2-(means[k]-y)**2 for k in means})
        yield dict(game_id=r["game_id"],date=r["date"],week=r["week"],**v)


@lru_cache(None)
def critical(w,family):
    return float(t.isf(.025/family,w-1))


def estimate(values):
    n = sum(map(len,values.values()))
    w = len(values)
    assert all(xs and all(map(isfinite,xs)) for xs in values.values())
    mu = fsum(x for xs in values.values() for x in xs)/n if n else None
    result = dict(games=n,weeks=w,estimate=mu,family=FAMILY,df=w-1 if w else None,
                  status="OK" if w>1 else "UNDEFINED_WEEKS",se=None)
    centered = {}
    if w>1:
        centered = {k:fsum(x-mu for x in xs) for k,xs in values.items()}
        assert abs(fsum(centered.values()))<1e-12
        result["se"] = sqrt(w/(w-1)*fsum(s*s for s in centered.values()))/n
    for name,size in (("point",1),("joint",FAMILY)):
        q = critical(w,size) if w>1 else None
        result[name+"_t"] = q
        result[name+"_low"] = mu-q*result["se"] if w>1 else None
        result[name+"_high"] = mu+q*result["se"] if w>1 else None
    return result,centered


def analyze(year,coverage,games,prior,out):
    key = dict(year=year,coverage=coverage)
    by_date = parent.dates.by_date(games)
    rows = [r for day in sorted(by_date) for r in contributions(by_date[day])]
    refs = [r for r in prior if r["year"]==year and r["coverage"]==coverage]
    targets = {}
    for omit in sorted({r["omit"] for r in refs}):
        base = [r for r in refs if r["omit"]==omit]
        assert len(base)==4 and {r["model"] for r in base}==set(parent.MODELS)
        targets[omit] = contrasts({r["model"]:r["delta"] for r in base})
    for k,expected in targets[""].items():
        weeks = defaultdict(list)
        for r in rows:
            weeks[r["week"]].append(r[k])
        assert set(weeks)==set(targets)-{""}
        summary,centered = estimate(weeks)
        assert abs(summary["estimate"]-expected)<1e-12
        out["intervals"].append(dict(**key,contrast=k,dates=len(by_date),**summary))
        total = fsum(r[k] for r in rows)
        for week,xs in sorted(weeks.items()):
            left = len(rows)-len(xs)
            loo = (total-fsum(xs))/left if left else None
            assert loo is not None and abs(loo-targets[week][k])<1e-12
            out["weeks"].append(dict(**key,contrast=k,week=week,games=len(xs),
                                     raw_sum=fsum(xs),centered_sum=centered[week],omitted_estimate=loo))


def run():
    local(HERE/"../../decisions/2026-12-30-nhl-count-coverage-intervals-protocol.md",PLAN)
    prior = parent.run()
    for name,digest in PINS.items():
        assert table(prior[name]).encode()==local(HERE/("count_market_coverage_"+name+".csv"),digest)
    games = records(local(HERE/"count_ranking_games.csv",parent.dates.RANK))
    quotes = parent.index(records(local(HERE/"anchor_market_pairs.csv",parent.MARKET)))
    covered = {q["date"] for q in quotes.values()}
    for r in games:
        r["observed"] = int(r["observed"])
        for k in parent.MODELS:
            r[k] = float(r[k])
    out = dict(intervals=[],weeks=[])
    for year in ("2024","2025"):
        for group in ("full","other_date"):
            selected = [r for r in games if r["year"]==year and (group=="full" or r["date"] not in covered)]
            analyze(year,group,selected,prior["scores"],out)
    assert len(out["intervals"])==FAMILY and len(out["weeks"])==900
    return out


if __name__=="__main__":
    for name,rows in run().items():
        print(name,len(rows))
        if "--save" in sys.argv:
            write_once("count_coverage_"+name,table(rows))
