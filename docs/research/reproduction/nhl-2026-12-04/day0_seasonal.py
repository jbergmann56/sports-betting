"""D0-ML-SEASON-01. Historical intercept-only calibration on replayed folds."""
from collections import Counter
from datetime import date,timedelta
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit,logit

import day0_pair as pair
from day0_forward import HERE,calibration,clustered,csv_report,holm,local
from slate_composition import monday,write_once

PLAN = "7d591af59a58be5da9a89c2cdc155b52d1db00d3d3272ab58885418b881cf1cb"
PINS = {
    "orientation":"fd33769d0597302926c6a68773e909ddcab578545ed8ded42fbac75103340942",
    "metrics":"c08c6c45ce60aa2643c074f9c2e29e271c486136017f00249c5580bfb104765f",
    "adjustments":"2e1a2076c7d33403e2d2f07155339885a701b97e6c16176f81cf436a7c2390f7",
    "contrasts":"5b8191bfffaaa1c9737019104642c63abedbc5e01b8a554e358eaa0d99479e01",
    "weeks":"8f12819787a644ab073f6207b73066ef8dadc12c7a371a9c5a197435b2c3484d",
    "games":"629f7a552766472b729b4cf7f7ec444c1359f99241bb462658fb2fd85f8efa2a",
}
METHODS = ("normalized","market","A","B")
TESTS = (("A","normalized"),("B","normalized"),("A","market"),("B","market"),("B","A"))


def prepare(home,db):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE.parents[1]/"decisions/2026-12-29-nhl-day0-seasonal-protocol.md",PLAN)
    data = pair.prepare(db,home)
    verified = pair.render(data)
    assert verified.keys()==PINS.keys()
    for label,rows in verified.items():
        assert csv_report(rows).encode()==local(HERE/("day0_pair_"+label+".csv"),PINS[label])
    assert len(data)==len({r["game_id"] for r in data})==3933
    assert Counter(r["season"] for r in data)=={2023:1311,2024:1310,2025:1312}
    assert all(monday(date.fromisoformat(r["day"]))==r["week"] for r in data)
    return sorted(data,key=lambda r:(r["day"],r["game_id"]))


def fit(rows):
    if {r["y"] for r in rows}!={0,1}:
        raise ValueError("Need both outcomes for a finite unpenalized intercept")
    x = logit(np.array([r["normalized"] for r in rows]))
    if not np.isfinite(x).all():
        raise ValueError("Invalid probability")
    wins = sum(r["y"] for r in rows)
    def residual(b):
        return expit(x+b).sum()-wins
    center = logit(wins/len(rows))
    intercept = brentq(residual,center-x.max()-1,center-x.min()+1,xtol=1e-14)
    error = abs(residual(intercept))
    assert error<=1e-8
    return intercept,error


def predict(p,b):
    q = float(expit(logit(p)+b))
    assert 0<q<1 and q+(1-q)==1.
    return q


def eligible(current,week):
    start = date.fromisoformat(week)
    assert start.weekday()==0
    cutoff = (start-timedelta(days=7)).isoformat()
    return cutoff,[r for r in current if r["day"]<cutoff]


def rolling(data,year):
    prior = [r for r in data if r["season"]==year-1]
    current = [r for r in data if r["season"]==year]
    assert prior and current
    assert len({r["game_id"] for r in prior+current})==len(prior)+len(current)
    last = max(r["day"] for r in prior)
    assert last<min(r["day"] for r in current)
    a,err = fit(prior)
    ledger,games = [],[]
    for week in sorted({r["week"] for r in current}):
        cutoff,extra = eligible(current,week)
        assert last<cutoff
        b,err_b = fit(prior+extra)
        test = [r for r in current if r["week"]==week]
        latest = max((r["day"] for r in extra),default=last)
        assert latest<cutoff<week<=min(r["day"] for r in test)
        ledger.append(dict(season=year,week=week,cutoff_exclusive=cutoff,prior_season=year-1,
                           prior_games=len(prior),current_games=len(extra),latest_A=last,latest_B=latest,
                           b_A=a,b_B=b,residual_A=err,residual_B=err_b,test_games=len(test)))
        for r in test:
            games.append({k:r[k] for k in ("game_id","day","season","week","role","normalized","market","y")}|
                         dict(A=predict(r["normalized"],a),B=predict(r["normalized"],b)))
    assert len(games)==len(current)
    return ledger,games


def perturb(data,year,original):
    # Change only a copied training label. Require both non-interference and a positive control.
    chosen = min((r for r in data if r["season"]==year and r["day"]>=f"{year}-01-01"),
                 key=lambda r:(r["day"],r["game_id"]))
    copy = [r|{"y":1-r["y"]} if r["game_id"]==chosen["game_id"] else r for r in data]
    altered,forecasts = rolling(copy,year)
    audit,games = original
    unchanged,changed = [],[]
    for ref,new in zip(audit,altered,strict=True):
        assert ref["b_A"]==new["b_A"]
        if chosen["day"]<ref["cutoff_exclusive"]:
            assert abs(ref["b_B"]-new["b_B"])>1e-8
            changed.append(ref["week"])
        else:
            assert ref["b_B"]==new["b_B"]
            unchanged.append(ref["week"])
    assert unchanged and changed
    for r,s in zip(games,forecasts,strict=True):
        assert r["game_id"]==s["game_id"] and r["A"]==s["A"]
        assert (r["B"]==s["B"])==(r["week"] in unchanged)
    return dict(season=year,perturbed_id=chosen["game_id"],game_day=chosen["day"],
                all_A_unchanged=len(altered),unchanged_B_weeks=len(unchanged),last_unchanged=max(unchanged),
                affected_B_weeks=len(changed),first_affected=min(changed))


def describe(rows,label):
    y = np.array([r["y"] for r in rows])
    scores,losses = [],{}
    for method in METHODS:
        p = np.array([r[method] for r in rows])
        assert np.all((p>0)&(p<1))
        losses[method] = -np.where(y,np.log(p),np.log1p(-p))
        intercept,slope = calibration(y,p)
        scores.append(dict(season=label,method=method,games=len(rows),weeks=len({r["week"] for r in rows}),
                           observed=y.mean(),predicted=p.mean(),bias=(p-y).mean(),log_loss=losses[method].mean(),
                           brier=((p-y)**2).mean(),intercept=intercept,slope=slope))
    return scores,losses


def compare(rows,losses):
    assert len({r["game_id"] for r in rows})==len(rows)
    years = np.array([r["season"] for r in rows])
    assert set(years)=={2024,2025}
    weeks = np.array([r["week"] for r in rows])
    groups = sorted(set(weeks))
    contrasts,omitted = [],[]
    for first,second in TESTS:
        delta = losses[first]-losses[second]
        row = dict(first=first,second=second,games=len(delta),weeks=len(groups),difference=delta.mean(),
                   without_2024=delta[years!=2024].mean(),without_2025=delta[years!=2025].mean())
        if len(groups)>=12:
            row.update(clustered(delta,weeks))
        contrasts.append(row)
        if len(groups)>1:
            for w in groups:
                ix = weeks==w
                omitted.append(dict(first=first,second=second,week=w,games=ix.sum(),
                                    contribution=delta[ix].sum()/len(delta),omitted_mean=delta[~ix].mean()))
    adjusted = holm({i:r.get("p_raw",1.) for i,r in enumerate(contrasts)})
    for i,r in enumerate(contrasts):
        if "p_raw" in r:
            r["p_holm"] = adjusted[i]
    return contrasts,omitted


def render(data):
    history,results,checks,scores = [],[],[],[]
    for y in (2024,2025):
        run = rolling(data,y)
        checks.append(perturb(data,y,run))
        ledger,games = run
        assert len(ledger)==28 and all(r["prior_games"]== (1311 if y==2024 else 1310) for r in ledger)
        history.extend(ledger)
        results.extend(games)
        scores.extend(describe(games,y)[0])
    assert len(results)==2622
    pooled,losses = describe(results,"pooled")
    contrasts,weekly = compare(results,losses)
    # Preserve the evaluation deltas, not a new operational forecast table.
    audit = []
    for i,r in enumerate(results):
        audit.append({k:r[k] for k in ("game_id","day","season","week","role")}|
                     {k+"_loss":v[i] for k,v in losses.items()})
    return dict(history=history,metrics=scores+pooled,contrasts=contrasts,weeks=weekly,checks=checks,games=audit)


if __name__=="__main__":
    data = prepare(Path.home(),Path("C:/Github/Sports-Betting/data/gambling.sqlite"))
    for label,rows in render(data).items():
        write_once("day0_seasonal_"+label,csv_report(rows))
