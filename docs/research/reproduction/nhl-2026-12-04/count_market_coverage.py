"""Within-date game differentiation by verified market coverage. Historical data only."""
from collections import Counter, defaultdict
from math import fsum
import sys

import count_market_variance as parent
import count_market_dates as dates
from count_market import limits, MARKET, index
from count_forward import HERE, local, records, table
from november_linkage import write_once

PLAN = "c426ee4be5aaecd2e0898e37e3ba8e959f03f584a1c774a02402bdf4dec0bd1f"
PINS = {
    "days":"64e328613d18d73947ca6cd6e46f40e76fa3856c00a6ac50243aae530b1d61d8",
    "scores":"77a8194eac6697030e0bb13668e2b448bd2d08bb5a1a22c3c11a4b676528b60a",
    "ranges":"c29a735b23f7e63cdbf744ce2e5084b933388cb12f30a7bb7d63ead08ede5372",
}
MODELS = dates.MODELS[1:]
GROUPS = ("verified","same_date","other_date")
TERMS = ("covariance","dispersion","delta")
TOL = 1e-12


def classify(games,quotes):
    by_day = dates.by_date(games)
    assert set(quotes)<={r["game_id"] for r in games}
    for day,rows in by_day.items():
        covered = any(r["game_id"] in quotes for r in rows)
        for r in rows:
            if r["game_id"] in quotes:
                assert quotes[r["game_id"]]["date"]==day
                r["coverage"] = "verified"
            else:
                r["coverage"] = "same_date" if covered else "other_date"
    return by_day


def per_date(rows,model):
    r = parent.components(rows,model)
    mean = fsum(g[model] for g in rows)/len(rows)
    ref = fsum((mean-g["observed"])**2 for g in rows)/len(rows)
    actual = fsum((g[model]-g["observed"])**2 for g in rows)/len(rows)
    delta = r["dispersion"]-2*r["covariance"]
    assert abs(delta-(actual-ref))<TOL
    return dict(**r,p_mean=mean,y_mean=r["overs"]/len(rows),delta=delta)


def reconcile(day,parts):
    assert day["games"]==sum(s["games"] for s in parts)
    def avg(fn):
        return fsum(s["games"]*fn(s) for s in parts)/day["games"]
    cov = avg(lambda s:(s["p_mean"]-day["p_mean"])*(s["y_mean"]-day["y_mean"]))
    var = avg(lambda s:(s["p_mean"]-day["p_mean"])**2)
    result = {}
    for k,v in zip(TERMS,(cov,var,var-2*cov)):
        own = avg(lambda s:s[k])
        assert abs(day[k]-own-v)<TOL
        result["within_"+k] = own
        result["between_"+k] = v
    return dict(**day,shared=int(len(parts)>1),**result)


def pool(rows):
    n = sum(s["games"] for s in rows)
    def weighted(k):
        return fsum(s["games"]*s[k] for s in rows)/n if n else None
    return dict(games=n,dates=len(rows),weeks=len({s["week"] for s in rows}),
                singletons=sum(s["games"]==1 for s in rows),mixed=sum(s["group"]=="mixed" for s in rows),
                status="OK" if n else "UNDEFINED_EMPTY",**{k:weighted(k) for k in TERMS})


def analyze(year,by_day,prior,out):
    for model in MODELS:
        buckets = defaultdict(list)
        for day,rows in sorted(by_day.items()):
            pieces = []
            for group in GROUPS:
                part = [g for g in rows if g["coverage"]==group]
                if part:
                    result = per_date(part,model)
                    pieces.append(result)
                    buckets[group].append(result)
            full = reconcile(per_date(rows,model),pieces)
            buckets["full"].append(full)
        key = dict(year=year,model=model)
        for group in (*GROUPS,"full"):
            rows = buckets[group]
            history = []
            for omit in [""]+sorted({r["week"] for r in rows}):
                keep = [r for r in rows if r["week"]!=omit]
                result = pool(keep)
                if group=="verified":
                    ref, = [r for r in prior if r["year"]==year and r["model"]==model and r["group"]=="all"
                            and r["kind"] in ("full","week") and r["omit"]==omit]
                    assert result["games"]==ref["games"]
                    assert all(abs(result[k]-ref[k])<TOL for k in TERMS[:2])
                    assert abs(result["delta"]-(ref["within"]-ref["outcome"]))<TOL
                if group=="full":
                    check = dict(**key,omit=omit,shared_dates=sum(r["shared"] for r in keep))
                    for k in TERMS:
                        for prefix in ("within_","between_"):
                            v = fsum(r["games"]*r[prefix+k] for r in keep)
                            check[prefix+k] = v/result["games"] if result["games"] else None
                        if result["games"]:
                            assert abs(check["within_"+k]+check["between_"+k]-result[k])<TOL
                    out["bridge"].append(check)
                history.append(result)
                out["scores"].append(dict(**key,coverage=group,omit=omit,**result))
            for k in TERMS:
                out["ranges"].append(dict(**key,coverage=group,part=k,**limits([r[k] for r in history])))


def run():
    local(HERE/"../../decisions/2026-12-30-nhl-count-market-coverage-protocol.md",PLAN)
    prior = parent.run()
    for name,digest in PINS.items():
        assert table(prior[name]).encode()==local(HERE/("count_market_variance_"+name+".csv"),digest)
    games = records(local(HERE/"count_ranking_games.csv",dates.RANK))
    quotes = index(records(local(HERE/"anchor_market_pairs.csv",MARKET)))
    for r in games:
        r["observed"] = int(r["observed"])
        assert r["observed"]==int(int(r["total"])>6.5)
        for model in MODELS:
            r[model] = float(r[model])
    assert Counter(r["year"] for r in games)=={"2024":1400,"2025":1398}
    classify(games,quotes)
    out = dict(scores=[],ranges=[],bridge=[])
    for year in ("2024","2025"):
        analyze(year,dates.by_date([r for r in games if r["year"]==year]),prior["scores"],out)
    return out


if __name__=="__main__":
    for name,rows in run().items():
        print(name,len(rows))
        if "--save" in sys.argv:
            write_once("count_market_coverage_"+name,table(rows))
