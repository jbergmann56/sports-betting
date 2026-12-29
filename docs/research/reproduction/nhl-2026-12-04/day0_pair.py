"""D0-ML-PAIR-01. Apply the existing pair operation to verified historical folds only."""
from collections import Counter
from math import isclose
from pathlib import Path

import numpy as np
import day0_forward as f
import day0_coverage as cov
from slate_composition import write_once

PLAN = "9f50ac54b6d204b7b28e21f95804200aefae80c01800d2905963ff3e1c601723"
GAMES = "5a86ff1af8548f3a8d2dd5fe0f9235250ba8519656a7e621a49c1bb6cd1da310"
KINDS = ("normalized","original","market")


def favorite(p):
    return "home" if p>.5 else "away" if p<.5 else "tie"


def pair(away,home,m,rt):
    for field in ("game_id","date","year","home","away","market","book_source"):
        assert away[field]==home[field]
    assert home["market"]=="ML" and (away["side"],home["side"])==("away","home")
    assert all(home[k]==m[v] for k,v in (("game_id","game_id"),("year","season_end"),
                                         ("date","date"),("away","away_abbr"),("home","home_abbr")))
    assert {float(r["outcome"]) for r in (away,home)}=={0.,1.}
    assert all(float(r[k])==0 for r in (away,home) for k in ("model_p_push","push"))
    prices = tuple(float(r["odds"]) for r in (away,home))
    assert prices==(float(m["ml_away"]),float(m["ml_home"]))
    assert all(abs(x)>=100 for x in prices)
    reference = rt["no_vig"](*prices)
    assert min(reference)>0 and isclose(sum(reference),1,rel_tol=0,abs_tol=1e-14)
    assert tuple(float(r["p_market"]) for r in (away,home))==reference
    a,h = (float(r["model_p_win"]) for r in (away,home))
    assert 0<a<1 and 0<h<1
    left,right = dict(raw_conditional_p=a),dict(raw_conditional_p=h)
    rt["enforce_pair"](left,right)
    q,p = left["coherent_conditional_p"],right["coherent_conditional_p"]
    assert q==a/(a+h) and p==1-q and isclose(p,h/(a+h),abs_tol=1e-15,rel_tol=0)
    assert 0<p<1 and p+q==1
    return dict(original=h,away_raw=a,normalized=p,market=reference[1],y=int(float(home["outcome"])))


def prepare(db,home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    f.local(f.HERE.parents[1]/"decisions/2026-12-29-nhl-day0-pair-protocol.md",PLAN)
    tables = f.inputs(db,home/"Downloads",home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED")
    counts,sample = f.replay(*tables)
    for name,content in f.render(counts,sample).items():
        assert content==(f.HERE/name).read_text(encoding="utf8")
    f.local(f.HERE/"day0_forward_metrics.csv",cov.METRICS)
    previous = {r["game_id"]:r for r in f.records(f.local(f.HERE/"day0_coverage_games.csv",GAMES))
                if r["market"]=="ML"}
    selected,_ = cov.coverage()
    rt = f.source.router()
    sides = {f.key(r):r for r in tables[2]}
    assert len(sides)==len(tables[2])==9236
    rows = []
    for x in sample:
        if x["market"]!="ML":
            continue
        g = x["gid"]
        prior = previous.pop(g)
        assert (prior["date"],prior["role"],prior["week"])==(str(x["day"]),x["role"],str(x["week"]))
        assert int(prior["covered"])==int(g in selected)
        values = pair(sides[g,"ML","away"],sides[g,"ML","home"],tables[-2][g],rt)
        assert (values["original"],values["market"],values["y"])==(x["model"],x["baseline"],x["y"])
        excess = cov.loss(x["y"],x["model"])-cov.loss(x["y"],x["baseline"])
        assert isclose(excess,float(prior["excess"]),abs_tol=1e-10,rel_tol=1e-9)
        rows.append(dict(game_id=g,season=x["year"],role=x["role"],day=str(x["day"]),
                         week=prior["week"],covered=int(prior["covered"]),**values))
    assert not previous and Counter(r["season"] for r in rows)=={2023:1311,2024:1310,2025:1312}
    return rows


def describe(rows,keys):
    y = np.array([r["y"] for r in rows])
    values,losses = {},{}
    scores = []
    for name in KINDS:
        p = values[name] = np.array([r[name] for r in rows])
        losses[name] = -np.where(y,np.log(p),np.log1p(-p))
        intercept,slope = f.calibration(y,p)
        scores.append(dict(**keys,method=name,observed=y.mean(),forecast=p.mean(),
                           log_loss=losses[name].mean(),brier=np.mean((p-y)**2),
                           bias=np.mean(p-y),intercept=intercept,slope=slope))
    a = np.array([r["away_raw"] for r in rows])
    h,p = values["original"],values["normalized"]
    shifts = p-h
    moves = Counter((favorite(left),favorite(right)) for left,right in zip(h,p,strict=True))
    effects = dict(**keys,mean_sum_error=np.mean(h+a-1),mean_abs_sum_error=np.mean(abs(h+a-1)),
                   mean_shift=shifts.mean(),mean_abs_shift=np.mean(abs(shifts)),max_abs_shift=max(abs(shifts)),
                   to_home=moves["away","home"],to_away=moves["home","away"],
                   flips=moves["away","home"]+moves["home","away"])
    for left in ("away","tie","home"):
        for right in ("away","tie","home"):
            effects[left+"_"+right] = moves[left,right]
    return scores,effects,losses


def contrasts(rows,losses):
    weeks = [r["week"] for r in rows]
    assert all(r["season"] in (2024,2025) for r in rows) and len({r["game_id"] for r in rows})==len(rows)
    comparisons,weekly = [],[]
    for other in ("original","market"):
        delta = losses["normalized"]-losses[other]
        blocks = sorted(set(weeks))
        out = dict(comparator=other,games=len(rows),weeks=len(blocks),difference=delta.mean())
        if len(blocks)>=12:
            out.update(f.clustered(delta,weeks))
        comparisons.append(out)
        if len(blocks)>1:
            for week in blocks:
                ix = np.array(weeks)==week
                weekly.append(dict(comparator=other,week=week,games=int(ix.sum()),mean=delta[ix].mean(),
                                   omit=delta[~ix].mean()))
    adjusted = f.holm({x["comparator"]:x.get("p_raw",1.) for x in comparisons})
    for x in comparisons:
        if "p_raw" in x:
            x["p_holm"] = adjusted[x["comparator"]]
    return comparisons,weekly


def rank_check(rows,season):
    h = np.array([r["original"] for r in rows])
    a = np.array([r["away_raw"] for r in rows])
    p = np.array([r["normalized"] for r in rows])
    assert np.array_equal(np.sign(h-a),np.sign(p-.5))
    return dict(season=season,games=len(rows),both_above=int(((h>.5)&(a>.5)).sum()),
                both_below=int(((h<.5)&(a<.5)).sum()),either_half=int(((h==.5)|(a==.5)).sum()),
                home_above_away_higher=int(((h>.5)&(a>h)).sum()),
                home_below_home_higher=int(((h<.5)&(h>a)).sum()))


def render(rows):
    metrics,adjustments = [],[]
    for season in (2023,2024,2025,"pooled"):
        sample = [r for r in rows if (r["season"]>=2024 if season=="pooled" else r["season"]==season)]
        for group in ("all",1,0):
            part = [r for r in sample if group=="all" or r["covered"]==group]
            keys = dict(season=season,covered=group,games=len(part),weeks=len({r["week"] for r in part}))
            scores,effects,losses = describe(part,keys)
            metrics.extend(scores)
            adjustments.append(effects)
            if season=="pooled" and group=="all":
                assert len(part)==2622 and keys["weeks"]==56
                comparisons,weekly = contrasts(part,losses)
    ledger = [dict(game_id=r["game_id"],day=r["day"],week=r["week"],season=r["season"],role=r["role"],
                   covered=r["covered"],raw_sum_error=r["original"]+r["away_raw"]-1,
                   change=r["normalized"]-r["original"],before=favorite(r["original"]),
                   after=favorite(r["normalized"]),
                   vs_original=cov.loss(r["y"],r["normalized"])-cov.loss(r["y"],r["original"]),
                   vs_market=cov.loss(r["y"],r["normalized"])-cov.loss(r["y"],r["market"])) for r in rows]
    orientation = []
    for season in (2023,2024,2025,"pooled"):
        sample = [r for r in rows if (r["season"]>=2024 if season=="pooled" else r["season"]==season)]
        orientation.append(rank_check(sample,season))
    return {"orientation":orientation,"metrics":metrics,"adjustments":adjustments,"contrasts":comparisons,"weeks":weekly,"games":ledger}


if __name__=="__main__":
    for name,table in render(prepare(Path("C:/Github/Sports-Betting/data/gambling.sqlite"),Path.home())).items():
        write_once("day0_pair_"+name,f.csv_report(table))
