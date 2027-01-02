"""Predeclared, unpriced NHL anchor recalibration. Historical diagnostics only."""
from bisect import bisect_right
from collections import Counter,defaultdict
from datetime import date,timedelta
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit,logit

from count_forward import HERE, calibration, clustered, holm, local, records, table
import structural_anchor as parent

PROTOCOL = "8e6edec120f571a158fcf58537a10d45a3aeeaca45f8a03faabbd4cc4a48351d"
GAMES = "62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237"
NAMES = {"anchor":"Anchor_probability","prior":"NHL-ANCHOR-PRIOR-v1","update":"NHL-ANCHOR-UPDATE-v1"}
PAIRS = (("prior","anchor"),("update","anchor"),("update","prior"))
sizes = {2023:1400,2024:1400,2025:1398}


def sources(package):
    local(HERE/"../../decisions/2026-12-29-nhl-anchor-season-protocol.md",PROTOCOL)
    archive = local(HERE/"structural_anchor_games.csv",GAMES)
    assert parent.reports(package)["games"].encode()==archive
    with ZipFile(package) as z:
        rows = records(parent.checked(z,parent.PRED))
    sample = []
    for r in rows:
        if not r["track"].endswith("_outcome"):
            continue
        k,y = r["track"][:2],int(r["season_end"])
        p = float(r["Anchor_probability"])
        obs = parent.outcomes(int(r["home_goals"]),int(r["away_goals"]))[k]
        assert 0<p<1 and obs==float(r["target"])
        assert y-1==int(r["base_fit_through_season"])==int(r["base_calibration_through_season"])
        sample.append(dict(game_id=r["game_id"],year=y,date=r["date"],market=k,anchor=p,observed=obs))
    assert Counter((r["year"],r["market"]) for r in sample)=={
        (y,k):n for y,n in sizes.items() for k in parent.FIELDS}
    assert len({(r["game_id"],r["market"]) for r in sample})==12594
    return sorted(sample,key=lambda r:(r["date"],r["game_id"],r["market"]))


def solve(x,y,w):
    assert len(x)==len(y)==len(w)>0 and np.isfinite(x).all()
    assert (w>0).all() and set(y)=={0,1}
    def balance(a):
        return np.sum(w*(expit(x+a)-y))
    a = brentq(balance,-40,40,xtol=1e-14)
    assert abs(balance(a))<1e-9
    return a


def fit_dates(previous,current):
    """Only the eligible prefix enters an update. Same-day forecasts share a fit."""
    all_rows = previous+current
    dates = [r["date"] for r in current]
    assert dates==sorted(dates) and previous[-1]["date"]<dates[0]
    n = len(previous)
    x = logit(np.array([r["anchor"] for r in all_rows]))
    y = np.array([r["observed"] for r in all_rows])
    weights = np.r_[np.full(n,100/n),np.ones(len(current))]
    static = solve(x[:n],y[:n],np.ones(n))
    for day,batch in groupby(current,key=lambda r:r["date"]):
        when = date.fromisoformat(day)
        cutoff = (when-timedelta(days=7)).isoformat()
        m = bisect_right(dates,cutoff)
        stop = n+m
        updated = solve(x[:stop],y[:stop],weights[:stop]) if m else static
        through = all_rows[stop-1]["date"]
        assert through<=cutoff and (m==len(current) or dates[m]>cutoff)
        yield dict(date=day,week=(when-timedelta(days=when.weekday())).isoformat(),
                   prior_games=n,prior_through=previous[-1]["date"],current_games=m,through=through,
                   cutoff_inclusive=cutoff,prior_shift=static,update_shift=updated),list(batch)


def forecast(sample):
    groups = defaultdict(list)
    for r in sample:
        groups[r["year"],r["market"]].append(r)
    games,dates = [],[]
    for year in parent.SIZES:
        for k in parent.FIELDS:
            previous,current = groups[year-1,k],groups[year,k]
            assert len(previous)==sizes[year-1] and len(current)==sizes[year]
            for fit,batch in fit_dates(previous,current):
                dates.append(dict(year=year,market=k,games=len(batch),**fit))
                for r in batch:
                    x = logit(r["anchor"])
                    p,q = expit(x+fit["prior_shift"]),expit(x+fit["update_shift"])
                    assert 0<p<1 and 0<q<1 and (fit["current_games"] or p==q)
                    games.append(dict(**r,week=fit["week"],prior=p,update=q))
    assert len(games)==8394 and len(dates)==1368
    return games,dates


def evaluate(games):
    summary,tests = [],[]
    for year in parent.SIZES:
        for k in parent.FIELDS:
            part = [r for r in games if (r["year"],r["market"])==(year,k)]
            def col(name):
                return np.array([r[name] for r in part])
            y,w = col("observed"),col("week")
            g = len(set(w))
            info = dict(year=year,market=k,games=len(y),dates=len(set(col("date"))),weeks=g,fragile=g<12)
            losses = {}
            for name,label in NAMES.items():
                p = col(name)
                losses[name] = -np.log(np.where(y==1,p,1-p))
                intercept,slope = calibration(y,p)
                summary.append(dict(**info,model=label,observed=y.mean(),predicted=p.mean(),
                    bias=(p-y).mean(),brier=((p-y)**2).mean(),log_loss=losses[name].mean(),
                    intercept=intercept,slope=slope,mean_abs_change=np.abs(p-col("anchor")).mean()))
            if year==2025:
                for a,b in PAIRS:
                    delta = losses[a]-losses[b]
                    stats = clustered(delta,w)
                    tests.append(dict(**info,first=a,second=b,mean=delta.mean(),
                        **{f:stats.get(f) for f in ("low","high","omit_min","omit_max","p_raw")}))
    assert len(tests)==9
    adjusted = holm({i:r["p_raw"] if r["p_raw"] is not None else 1. for i,r in enumerate(tests)})
    for i,r in enumerate(tests):
        r["holm"] = adjusted[i] if r["p_raw"] is not None else None
    return summary,tests


def reports(package):
    if not __debug__:
        raise RuntimeError("Assertions required")
    sample = sources(package)
    games,dates = forecast(sample)
    summary,tests = evaluate(games)
    return dict(seed=table([r for r in sample if r["year"]==2023]),dates=table(dates),games=table(games),
                summary=table(summary),tests=table(tests))


if __name__=="__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        path = HERE/f"anchor_season_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
