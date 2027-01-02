"""Separate daily mean errors from within-date differences on historical 6.5 markets."""
from collections import Counter, defaultdict
from itertools import combinations
from math import fsum, isfinite
import sys

import count_market as parent
from count_forward import HERE, local, records, table
from november_linkage import write_once

PLAN = "7a8de6dfde96063bd68b537db64a0f7b8709197408709105bfbbd5fecd4b7365"
RANK = "aa8b79e9ea7564255456546312d33bae0bc1fb72d149a8c543e7135661f01baf"
PINS = {
    "scores":"92b5d225be85d496b22c2df4627480d6787d5f68ee9bf4a3e93f359e6ab1d346",
    "gaps":"5ac83d46e9790591faedf7a3de721cceba2be91f6b9507d68f7e4239afcafaba",
    "ranges":"56b92b882ae103b8c0924eb44f606c691b5a05a1d67eb13412c783a75abf1d8b",
}
MODELS = ("market","STRUCT_EXP","STRUCT_ONE","TIE_EXP","TIE_ONE")
PARTS = ("brier","daily","within")


def inputs():
    local(HERE/"../../decisions/2026-12-30-nhl-count-market-dates-protocol.md",PLAN)
    prior = parent.run()
    for key,digest in PINS.items():
        assert table(prior[key]).encode()==local(HERE/("count_market_"+key+".csv"),digest)
    quotes = parent.index(records(local(HERE/"anchor_market_pairs.csv",parent.MARKET)))
    ids = parent.clubs()
    games = []
    for r in records(local(HERE/"count_ranking_games.csv",RANK)):
        gid = r["game_id"]
        if gid not in quotes:
            continue
        q = quotes.pop(gid)
        year = r["year"]
        assert q["role"]=={"2024":"development","2025":"holdout_2025"}[year]
        assert int(q["fit_through"])==int(year)-1
        r.update(observed=int(r["observed"]),anchor=float(r["anchor"]))
        r["market"] = parent.pair(q,r,ids[gid])
        for model in MODELS[1:]:
            r[model] = float(r[model])
        games.append(r)
    assert not quotes and Counter(r["year"] for r in games)=={"2024":41,"2025":27}
    return games,prior["scores"]


def by_date(games):
    buckets = defaultdict(list)
    seen = set()
    for g in games:
        assert g["game_id"] not in seen and g["observed"] in (0,1)
        seen.add(g["game_id"])
        buckets[g["date"]].append(g)
    assert all(len({g["week"] for g in group})==1 for group in buckets.values())
    return buckets


def day_result(group,model):
    assert group and all(isfinite(g[model]) and 0<g[model]<1 for g in group)
    n = len(group)
    errors = [g[model]-g["observed"] for g in group]
    mean = fsum(errors)/n
    brier = fsum(x*x for x in errors)/n
    within = fsum((x-mean)**2 for x in errors)/n
    assert abs(brier-mean**2-within)<1e-12
    wins = losses = ties = 0
    for a,b in combinations(group,2):
        if a["observed"]==b["observed"]:
            continue
        d = (a["observed"]-b["observed"])*(a[model]-b[model])
        wins += d>0
        losses += d<0
        ties += d==0
    return dict(date=group[0]["date"],week=group[0]["week"],games=n,overs=sum(g["observed"] for g in group),
                mean_error=mean,brier=brier,daily=mean**2,within=within,correct=wins,wrong=losses,tied=ties)


def pool(days):
    n = sum(d["games"] for d in days)
    singles = sum(d["games"]==1 for d in days)
    pairs = {k:sum(d[k] for d in days) for k in ("correct","wrong","tied")}
    m = sum(pairs.values())
    scores = {k:fsum(d[k]*d["games"] for d in days)/n if n else None for k in PARTS}
    if n:
        assert abs(scores["brier"]-scores["daily"]-scores["within"])<1e-12
    return dict(games=n,dates=len(days),weeks=len({d["week"] for d in days}),singleton_dates=singles,
                singleton_games=singles,**scores,pair_dates=sum(0<d["overs"]<d["games"] for d in days),
                pairs=m,**pairs,rank=(pairs["correct"]+0.5*pairs["tied"])/m if m else None,
                status="NO_GAMES" if not n else "NO_OPPOSITE_PAIRS" if not m else "OK")


def analyze(year,games,baseline,out):
    groups = by_date(games)
    weeks = sorted({r["week"] for r in games})
    market = {}
    for model in MODELS:
        key = dict(year=year,model=model)
        days = [day_result(groups[d],model) for d in sorted(groups)]
        out["days"].extend(dict(**key,**r) for r in days)
        series = []
        for omit in [""]+weeks:
            score = pool([d for d in days if d["week"]!=omit])
            if model=="market":
                market[omit] = score
            gaps = {"gap_"+k:score[k]-market[omit][k] if score["games"] else None for k in PARTS}
            if score["games"]:
                assert abs(gaps["gap_brier"]-gaps["gap_daily"]-gaps["gap_within"])<1e-12
            if not omit and model!="market":
                ref, = [r for r in baseline if str(r["year"])==year and r["model"]==model
                        and r["group"]=="matched" and r["phase"]=="all"]
                assert ref["games"]==score["games"] and ref["weeks"]==len(weeks)
                assert abs(score["brier"]-ref["brier"])<1e-12
                assert abs(market[omit]["brier"]-ref["market_brier"])<1e-12
                assert abs(gaps["gap_brier"]-ref["vs_market_brier"])<1e-12
            row = dict(**key,omitted=omit,**score,**gaps)
            series.append(row)
            out["scores"].append(row)
        if model!="market":
            for part in PARTS:
                field = "gap_"+part
                v = [r[field] for r in series]
                out["ranges"].append(dict(**key,component=part,**parent.limits(v)))


def run():
    games,baseline = inputs()
    out = dict(days=[],scores=[],ranges=[])
    for year in ("2024","2025"):
        analyze(year,[g for g in games if g["year"]==year],baseline,out)
    assert [len(v) for v in out.values()]==[130,85,24]
    return out


if __name__=="__main__":
    for name,rows in run().items():
        print(name,len(rows))
        if "--save" in sys.argv:
            write_once("count_market_dates_"+name,table(rows))
