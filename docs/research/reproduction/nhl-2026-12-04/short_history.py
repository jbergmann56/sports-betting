"""Season-forward NHL team window study. Historical outcomes only, no market inputs."""
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path

import numpy as np
from scipy.stats import poisson
from threadpoolctl import threadpool_limits
import count_distribution as parent
import count_forward as f
from count_tie import RATES
from count_forward import HERE, local, records, table
from november_linkage import write_once
import v13_selections as archive
import v13_window as history

DESIGN = "9b90d8906ed7c75c9cc58533622716e450c9723bc9f363f86375be951a349c2d"
YEARS = (2023, 2024, 2025)
PAIRS = (("FIXED","EXP"), ("REFIT","EXP"), ("REFIT","FIXED"))


def screen(kind, minimum, regime, complete, gap):
    if kind != "R":
        return "PLAYOFF"
    if minimum == 0:
        return "OPENER"
    if minimum >= 10:
        return "FULL"
    if regime != "previous_season":
        return "OTHER_STRENGTH"
    if not complete:
        return "NO_SAME_CLUB_PRIOR"
    if gap < 12*3600:
        return "START_GAP"
    return "PAIRED"


def source_ids(g, by, w, side):
    club = g[side+"_abbr"]
    ids = []
    for group in ("history","carry"):
        seq = w[side+"_"+group].split("|") if w[side+"_"+group] else []
        for i in seq:
            p = by[i]
            assert p["date"] < g["date"] and club in (p["home_abbr"],p["away_abbr"])
            if group=="carry":
                assert p["game_type"]=="R" and int(p["season_end"])+1==int(g["season_end"])
            else:
                assert p["season_end"]==g["season_end"]
        ids.extend(seq)
    assert len(set(ids))==len(ids)<=w["window"]
    return ids


def prepare(games, frame):
    by = {g["game_id"]:g for g in games}
    windows = defaultdict(dict)
    for r in history.history_windows(games):
        windows[r["game_id"]][r["window"]] = r
    assert len(windows)==len(by)==6551
    starts = {i:datetime.fromisoformat(g["start_time_utc"]) for i,g in by.items()}
    last_season = {}
    for year in range(2021,2025):
        last_season[year] = max(starts[i] for i,g in by.items() if int(g["season_end"])==year)
    changed = frame.copy()
    ledger = []
    for idx,g in frame.iterrows():
        i = str(idx)
        a = by[i]
        year = int(a["season_end"])
        assert a["date"]==g.date and int(a["total_goals"])==g.total_goals
        small = min(int(a[s+"_games_before"]) for s in history.SIDES)
        if g.game_type!="R" or small==0 or small>=10:
            continue
        sources = []
        detail = {}
        complete = True
        for n in (5,10):
            w = windows[i][n]
            for s in history.SIDES:
                ids = source_ids(a,by,w,s)
                sources.extend(ids)
                complete &= len(ids)==n
                for k in ("history","carry"):
                    detail[f"{s}_{k}{n}"] = w[s+"_"+k]
        assert i not in sources
        latest = max([last_season[year-1]]+[starts[p] for p in sources])
        gap = int((starts[i]-latest).total_seconds())
        status = screen(g.game_type,small,g.srs_input_regime,complete,gap)
        ledger.append(dict(game_id=idx,season=year,date=g.date,away=g.away_abbr,home=g.home_abbr,
                           away_n=int(g.away_games_before),home_n=int(g.home_games_before),
                           minimum=small,status=status,latest_input_start=latest.isoformat(),
                           target_start=g.start_time_utc,gap_seconds=gap,**detail))
        if status=="PAIRED":
            for n in (5,10):
                for s in history.SIDES:
                    if windows[i][n][s+"_n"]==n:
                        continue
                    for metric in ("gf","ga"):
                        changed.at[idx,f"{s}_{metric}_last{n}"] = windows[i][n][f"{s}_{metric}_filled"]
    x,y = f.features(frame),f.features(changed)
    assert x.iloc[:,4:].equals(y.iloc[:,4:]) and x.isna().equals(y.isna())
    qualified = [r["game_id"] for r in ledger if r["status"]=="PAIRED"]
    assert x.drop(qualified).equals(y.drop(qualified)) and not y.loc[qualified].isna().any().any()
    return x,y,ledger


def load(root):
    local(HERE/"../../decisions/2026-12-29-nhl-short-history-protocol.md", DESIGN)
    games,_ = archive.history(root)
    archive.verify_schedule(games)
    master = f.count.inputs(root)[0]
    d = master[master.season_end.between(2022,2025)]
    assert len(d)==5599
    parent.chronology(d)
    manifest = json.loads(local(HERE/"count_forward_fits.json",parent.FITS))
    overlap = records(local(HERE/"count_forward_predictions.csv",manifest["prediction_sha256"]))
    rates = parent.predict(d,manifest,overlap)
    assert table(rates).encode()==local(HERE/"count_distribution_rates.csv",RATES)
    return games,d.set_index("game_id",drop=False),manifest["folds"],{r["game_id"]:r for r in rates}


def rate(values,stats,coefficients,intercept):
    assert np.isfinite(values).all() and (stats[:,3]>0).all()
    return np.exp((values-stats[:,1])/stats[:,3] @ np.array(coefficients)+intercept)


def project(frame, fits, prior, x, alt, audit):
    rows,params = [],[]
    for year in YEARS:
        train = frame[frame.season_end<year]
        qualified = [r for r in audit if r["season"]==year and r["status"]=="PAIRED"]
        ids = [r["game_id"] for r in qualified]
        assert train.date.max()<frame.loc[ids].date.min()
        ref = fits[f"NHL-COUNT-STRUCT-EXP-v1/{year}"]
        assert ref["train_ids"]==train.index.tolist() and ref["features"]==list(alt)
        assert ref["last"]==year-1 and ref["first"]==2022
        baseline = float(train.loc[train.season_end==year-1,"total_goals"].mean())
        saved = np.array(ref["transform"])
        original = rate(x.loc[ids].to_numpy(),saved,ref["coefficients"],ref["intercept"])
        fixed = rate(alt.loc[ids].to_numpy(),saved,ref["coefficients"],ref["intercept"])
        tx = alt.loc[train.index]
        stats,beta,k = f.count.fit(tx,train.total_goals)
        refit = rate(alt.loc[ids].to_numpy(),stats,beta[:-1],beta[-1])
        params.append(dict(version="NHL-COUNT-CARRY-REFIT-v1",target=year,from_year=2022,through=train.date.max(),
                           n=len(train),modified_windows=sum(r["season"]<year and r["status"]=="PAIRED" for r in audit),
                           training_sha=f.digest(tx.assign(goals=train.total_goals)),test_sha=f.digest(alt.loc[ids]),
                           features="|".join(tx.columns),alpha=10,iterations=k,
                           transform=json.dumps(stats.tolist()),coefficients=json.dumps(beta[:-1].tolist()),
                           intercept=beta[-1],previous_mean=baseline))
        for j,i in enumerate(ids):
            q = prior[i]
            assert q["year"]==year and q["date"]==qualified[j]["date"] and abs(q["EXP"]-original[j])<1e-12
            rows.append(dict(game_id=i,year=year,date=q["date"],week=q["week"],role=frame.at[i,"validation_role"],
                             minimum=qualified[j]["minimum"],EXP=q["EXP"],FIXED=fixed[j],REFIT=refit[j],
                             PRIOR=baseline))
    assert len(rows)==len({r["game_id"] for r in rows})
    return rows,params


def losses(rows, totals, label, metrics):
    goals = np.array([totals[r["game_id"]] for r in rows])
    assert len(goals)>0 and np.all(goals>=0)
    over = (goals>6.5).astype(float)
    out = {}
    for k in ("PRIOR","EXP","FIXED","REFIT"):
        rates = np.array([r[k] for r in rows])
        assert np.all((rates>0)&np.isfinite(rates))
        out[k] = -poisson.logpmf(goals,rates)
        prob = poisson.sf(6,rates)
        metrics.append(dict(group=label,model=k,games=len(rows),weeks=len({r["week"] for r in rows}),
                            goals=goals.mean(),predicted=rates.mean(),bias=np.mean(rates-goals),
                            mae=np.abs(rates-goals).mean(),nll=out[k].mean(),over65=over.mean(),
                            mean_p=prob.mean(),brier=np.mean((prob-over)**2)))
    return out


def analyze(rows,totals):
    assert len({r["game_id"] for r in rows})==len(rows)
    primary = [r for r in rows if r["year"] in (2024,2025)]
    metrics,tests = [],[]
    values = losses(primary,totals,"primary",metrics)
    for yr in YEARS:
        losses([r for r in rows if r["year"]==yr],totals,str(yr),metrics)
    for lo,hi in ((1,4),(5,9)):
        losses([r for r in primary if lo<=r["minimum"]<=hi],totals,f"prior_{lo}_{hi}",metrics)
    weeks = [r["week"] for r in primary]
    years = np.array([r["year"] for r in primary])
    for a,b in PAIRS:
        delta = values[a]-values[b]
        stats = f.clustered(delta,weeks)
        earlier,later = [delta[years==yr].mean() for yr in (2024,2025)]
        tests.append(dict(pair=a+"-"+b,n=len(delta),weeks=len(set(weeks)),fragile=len(set(weeks))<12,
                          mean=delta.mean(),omit_2025=earlier,omit_2024=later,equal_seasons=(earlier+later)/2,
                          **{k:stats.get(k) for k in ("low","high","omit_min","omit_max","p_raw")}))
    adj = f.holm({r["pair"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for t in tests:
        t["holm"] = adj[t["pair"]] if t["p_raw"] is not None else None
    return metrics,tests


def run(root):
    with threadpool_limits(limits=1):
        games,frame,fits,prior = load(root)
        x,alt,audit = prepare(games,frame)
        rows,params = project(frame,fits,prior,x,alt,audit)
        metrics,tests = analyze(rows,frame.total_goals)
    for name,group in (("windows",audit),("fits",params),("rates",rows),("metrics",metrics),("tests",tests)):
        write_once("short_history_"+name,table(group))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs")
