"""Historical 1y vs 2y aggregate margin estimates. No operational forecasts."""
from collections import Counter, defaultdict
from datetime import date,timedelta
from pathlib import Path
from statistics import fmean

import numpy as np
import gs_earlier as g
from gs_earlier import yr,v,write_once,threadpool_limits

PLAN = "2c763015bf5a0c0a46f1dbd260e94702434e634ba51d02ba74b70d537de09325"
DAYS = "2e692de7134966c0cccd49e4d428238ca3f80d41a07ebc290ce61594328e7a2f"
VERSION = "NHL-GS-MARGIN-2Y-v1"
SIZES = {2021:866,2022:1312,2023:1311,2024:1310}
TARGETS = {2023:(177,1299),2024:(181,1300),2025:(178,1312)}
EXCLUSIONS = {"2023":{"2022-12-17"},**yr.EXCLUDE}


def two_year(train,target):
    seasons = {target-2,target-1}
    if {int(r["season_end"]) for r in train}!=seasons:
        raise ValueError("Two preceding seasons required")
    if any(r["status"]!="TRAIN" or r["role"]!="development" for r in train):
        raise ValueError("Non-development observation in fit")
    if len({r["game_id"] for r in train})!=len(train):
        raise ValueError("Duplicate training observation")
    hist = defaultdict(Counter)
    counts = np.zeros((5,25),dtype=int)
    for r in train:
        k = r["bucket"]
        assert k in range(5) and abs(r["margin"])<=12
        hist[k][r["home_goals"]-r["away_goals"]]+=1
        counts[k,12-r["margin"]]+=1
    if set(hist)!=set(range(5)):
        raise ValueError("Empty group")
    totals = sum(hist.values(),Counter())
    n = len(train)
    sizes = counts.sum(axis=1)
    pool = counts.sum(axis=0)/n
    bins = (counts+100*pool)/(sizes[:,None]+100)
    weights = {k:{x:n*h[x]+100*c for x,c in totals.items()} for k,h in hist.items()}
    weights[None] = totals
    for k,w in weights.items():
        expected = [w.get(-i,0)/sum(w.values()) for i in range(-12,13)]
        np.testing.assert_allclose(pool if k is None else bins[k],expected,rtol=0,atol=1e-14)
    return bins,pool,weights,tuple(map(int,sizes))


def partition(games,target,mode):
    if mode not in ("stored","rational","without_reversal"):
        raise ValueError("Unknown comparison")
    train,slates = [],defaultdict(list)
    for original in games:
        r = g.variant(original,mode)
        season = int(r["season_end"])
        if target-2<=season<target and r["status"]!="BLOCKED_MISSING_ML":
            train.append(r)
        if season==target:
            slates[r["date"]].append(r)
    for s in (target-2,target-1):
        omit = int(mode=="without_reversal" and s==2022)
        assert sum(int(r["season_end"])==s for r in train)==SIZES[s]-omit
    assert sum(r["derived"] for r in train)==(6 if target<=2024 else 0)
    assert sum(map(len,slates.values()))==len({r["game_id"] for group in slates.values() for r in group})==1312
    assert max(r["date"] for r in train)<min(slates)
    return train,slates


def fold(games,target,mode,prior,ref):
    train,slates = partition(games,target,mode)
    year = str(target)
    cutoff = max(r["date"] for r in train)
    recent = [r for r in train if int(r["season_end"])==target-1]
    one = yr.fit(recent,year)
    two = two_year(train,target)
    verify = target==2025 and mode=="stored"
    if verify:
        for a,b in zip(v.fit(train),two[:2],strict=True):
            np.testing.assert_array_equal(a,b)
    rows,skip = [],set()
    for day,group in sorted(slates.items()):
        if yr.verify_day(group,year,cutoff):
            skip.add(day)
            continue
        actual = sum(r["margin"] for r in group)
        d = date.fromisoformat(day)
        row = dict(year=year,mode=mode,date=day,week=str(d-timedelta(days=d.weekday())),games=len(group),
                   margin=actual,training_end=cutoff,source_role=group[0]["role"])
        for tag,model in (("one",one),("two",two)):
            scores,tails = yr.predict(group,actual,*model[:3],True)
            row.update({tag+"_"+m:scores[m] for m in yr.METRICS})
            row.update({f"{tag}_{h}":p for h,p in zip(yr.h.LINES,tails,strict=True)})
        key = "stored" if mode=="without_reversal" and target>2023 else mode
        base = prior[key,day]
        assert all(row[k]==base[k] for k in row if k!="mode" and not k.startswith("two_"))
        if verify:
            assert (len(group),actual)==(ref[day]["games"],ref[day]["margin"])
            for k,value in scores.items():
                if k!="spread_brier":  # Four-threshold score is checked against the later ledger below.
                    assert value==ref[day]["v13_"+k]
        rows.append(row)
    assert skip==EXCLUSIONS[year]
    assert (len(rows),sum(r["games"] for r in rows))==TARGETS[target]
    if verify:
        by_day = {r["date"]:r for r in rows}
        thresholds = v.records(v.local(v.HERE/"gs_handicap_dates.csv",yr.DATED))
        assert len(thresholds)==712
        scores = v.records(v.local(v.HERE/"gs_one_year_dates.csv",g.PRIOR["gs_one_year_dates"]))
        original = {r["date"]:r["v13_spread_brier"] for r in scores if r["year"]=="2025"}
        assert original=={d:format(r["two_spread_brier"],".10g") for d,r in by_day.items()}
        for t in thresholds:
            assert format(by_day[t["date"]]["two_"+t["home_handicap"]],".10g")==t["v13"]
    fit = dict(target=year,mode=mode,short=yr.VERSION,long=VERSION,one_games=len(recent),two_games=len(train),
               one_start=min(r["date"] for r in recent),two_start=min(r["date"] for r in train),cutoff=cutoff,
               one_bins=" ".join(map(str,one[3])),two_bins=" ".join(map(str,two[3])),
               dates=len(rows),first=rows[0]["date"],last=rows[-1]["date"],games=sum(r["games"] for r in rows),
               excluded=" ".join(sorted(skip)),ties=sum(r["margin"]==0 for r in rows))
    return fit,rows


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    v.local(v.HERE.parents[1]/"decisions/2026-12-29-nhl-gs-window-protocol.md",PLAN)
    previous = g.run(home)[4]
    assert v.csv_report(previous).encode()==v.local(v.HERE/"gs_earlier_dates.csv",DAYS)
    prior = {(r["mode"],r["date"]):r for r in previous}
    assert len(prior)==len(previous)
    extra = v.records(v.local(v.HERE/"earlier_ml_derived.csv",g.PRIOR["earlier_ml_derived"]))
    data,_,_ = g.games(home,extra)
    fits,days,tests,diagnostics = [],[],[],[]
    with threadpool_limits(limits=1):
        ref = {r["date"]:r for r in v.evaluate([r for r in data if int(r["season_end"])>=2023])[0]}
        for target in (2025,2024,2023):
            by_mode = {}
            for mode in ("stored","rational","without_reversal"):
                fit,rows = fold(data,target,mode,prior,ref)
                fits.append(fit)
                days.extend(rows)
                by_mode[mode] = rows
            for m in yr.METRICS:
                result = yr.compare(by_mode["stored"],"two",m)
                tests.append(result)
                for mode,rows in by_mode.items():
                    pairs = [(a,b) for a,b in zip(by_mode["stored"],rows,strict=True)
                             if m!="decisive_log" or a["margin"]!=0]
                    assert all(a["date"]==b["date"] and a["margin"]==b["margin"] for a,b in pairs)
                    one,two = "one_"+m,"two_"+m
                    diff = [r[one]-r[two] for _,r in pairs]
                    base = [r[one]-r[two] for r,_ in pairs]
                    diagnostics.append(dict(year=target,mode=mode,score=m,dates=len(diff),
                        difference=fmean(diff),shift=fmean(diff)-fmean(base),
                        reversed_mean=int(fmean(base)*fmean(diff)<0),
                        changed_dates=sum(abs(x-y)>1e-12 for x,y in zip(base,diff,strict=True)),
                        reversed_dates=sum(x*y<0 for x,y in zip(base,diff,strict=True))))
    assert len(tests)==9
    adjusted = v.holm({i:r.get("p",1.) for i,r in enumerate(tests)})
    for i,r in enumerate(tests):
        if "p" in r:
            r["holm"] = adjusted[i]
    return fits,days,tests,diagnostics


if __name__=="__main__":
    for k,rows in zip(("fits","dates","tests","diagnostics"),run(Path.home()),strict=True):
        write_once("gs_window_"+k,v.csv_report(rows))
