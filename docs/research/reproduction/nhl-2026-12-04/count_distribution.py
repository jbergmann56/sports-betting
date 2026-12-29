"""Historical Count v1 distribution checks using the locked prior-season fits."""
from collections import defaultdict
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import poisson
from threadpoolctl import threadpool_limits

from count_forward import (HERE, PINS, VERSIONS, clustered, count, digest, features, holm,
                           local, official, ratings, records, table)

PROTOCOL = "690c19e29af231eec073fabe049b3f13748db9514eadb50d19e47aea05945269"
FITS = "7ef5b924075f95c3de63cc49f2ad94c866b926eacc1da0ffb477e5daaf72986b"


def verify_team(game, side, rows):
    assert len(rows) == game[side+"_games_before"]
    last = game[side+"_history_through"]
    if not rows:
        assert pd.isna(last)
        assert all(pd.isna(game[side+"_"+field]) for field in
                   ("days_since_game","back_to_back","gf_last5","gf_last10","ga_last5","ga_last10"))
        return
    assert rows[-1][0] == last < game["date"]
    days = (date.fromisoformat(game["date"])-date.fromisoformat(last)).days
    assert game[side+"_days_since_game"] == days
    assert game[side+"_back_to_back"] == int(days == 1)
    for n in (5,10):
        for i, field in enumerate(("gf","ga"),1):
            value = np.mean([row[i] for row in rows[-n:]])
            assert abs(game[f"{side}_{field}_last{n}"]-value) < 1e-8


def chronology(d):
    def regular(year):
        frame = d[(d.season_end == year) & (d.game_type == "R")]
        assert len(frame) == 1312 and frame.home_abbr.nunique() == 32
        return frame.to_dict("records"), sorted(set(frame.home_abbr))

    for year in (2023,2024,2025):
        reg, teams = regular(year)
        prev = ratings(*regular(year-1))
        prior = np.array([prev["ARI" if t=="UTA" else t] for t in teams])
        history = defaultdict(list)
        previous = []
        for day, frame in d[d.season_end == year].groupby("date",sort=True):
            games = frame.to_dict("records")
            current = ratings(previous,teams,prior)
            for g in games:
                early = g["analysis_week"] <= 7
                strength = dict(zip(teams,prior)) if early else current
                assert g["feature_cutoff_exclusive"] == day
                assert g["srs_input_regime"] == ("previous_season" if early else "current_season_pregame")
                for side in ("away","home"):
                    team = g[side+"_abbr"]
                    verify_team(g,side,history[team])
                    assert g[side+"_srs_source_season"] == year-int(early)
                    assert abs(g[side+"_model_srs"]-strength[team]) < 1e-8
            # Append after checking every target on the same league date.
            for g in games:
                if g["game_type"] == "R":
                    previous.append(g)
                for a,b in (("away","home"),("home","away")):
                    history[g[a+"_abbr"]].append((day,g[a+"_goals"],g[b+"_goals"]))
        assert len(previous) == len(reg)


def predict(d, manifest, overlap):
    assert manifest["master"] == count.MASTER and manifest["pins"] == PINS
    d = d.set_index("game_id",drop=False)
    x = features(d)
    rows = []
    for year in (2023,2024,2025):
        target = d[d.season_end == year]
        ids = [int(r["game_id"]) for r in overlap if int(r["year"]) == year]
        test = x.loc[target.index]
        rates = {}
        for k in VERSIONS:
            f = manifest["folds"][f"NHL-COUNT-STRUCT-{k}-v1/{year}"]
            start = 2022 if k=="EXP" else year-1
            train = d[d.season_end.between(start,year-1)]
            assert train.index.tolist() == f["train_ids"] and train.date.max() < target.date.min()
            assert digest(x.loc[train.index].assign(goals=train.total_goals)) == f["train_sha256"]
            assert digest(test.loc[ids]) == f["target_sha256"] and list(test) == f["features"]
            if k=="EXP":
                baseline = float(train.total_goals.mean())
            stats = np.asarray(f["transform"])
            z = (np.where(test.isna(),stats[:,0],test.to_numpy())-stats[:,1])/stats[:,3]
            rates[k] = np.exp(z@np.array(f["coefficients"])+f["intercept"])
            assert np.isfinite(rates[k]).all() and min(rates[k]) > 0
        for i,g in enumerate(target.itertuples()):
            day = date.fromisoformat(g.date)
            rows.append(dict(game_id=g.game_id,year=year,date=g.date,phase=g.game_type,
                             week=(day-timedelta(days=day.weekday())).isoformat(),constant=baseline,
                             EXP=rates["EXP"][i],ONE=rates["ONE"][i]))
    by_id = {r["game_id"]:r for r in rows}
    assert len(by_id) == len(rows) == 4198 and len(overlap)==175
    for old in overlap:
        new = by_id[int(old["game_id"])]
        for k in VERSIONS:
            assert abs(new[k]-float(old[k+"_mu"])) < 1e-13
    return rows

def summarize(rows, totals, group, metrics):
    goals = np.array([totals[r["game_id"]] for r in rows])
    assert np.all(goals>=0) and np.all(goals.astype(int)==goals)
    weeks = [r["week"] for r in rows]
    deltas = {}
    for k in ("constant",*VERSIONS):
        mu = np.array([r[k] for r in rows])
        loss = -poisson.logpmf(goals,mu)
        p6,p7 = poisson.pmf(6,mu),poisson.pmf(7,mu)
        metrics.append(dict(group=group,method=k,n=len(mu),weeks=len(set(weeks)),
                            mean_goals=goals.mean(),variance=goals.var(),mean_rate=mu.mean(),
                            squared_error_over_rate=np.mean((goals-mu)**2/mu),log_loss=loss.mean(),
                            observed6=np.mean(goals==6),forecast6=p6.mean(),
                            observed7=np.mean(goals==7),forecast7=p7.mean()))
        if k == "constant":
            base = loss
        else:
            deltas[k+"_loss"] = loss-base
            deltas[k+"_six"] = p6-(goals==6)
            deltas[k+"_seven"] = p7-(goals==7)
    return deltas,weeks


def evaluate(rows,totals):
    primary = [r for r in rows if r["year"] in (2024,2025)]
    metrics,tests = [],[]
    differences,weeks = summarize(primary,totals,"primary",metrics)
    for year in (2023,2024,2025):
        segment = [r for r in rows if r["year"] == year]
        summarize(segment,totals,str(year),metrics)
        for phase in ("R","P"):
            summarize([r for r in segment if r["phase"]==phase],totals,f"{year}_{phase}",metrics)
    for phase in ("R","P"):
        summarize([r for r in primary if r["phase"]==phase],totals,"primary_"+phase,metrics)
    for name,delta in differences.items():
        stats = clustered(delta,weeks)
        tests.append(dict(test=name,n=len(delta),weeks=len(set(weeks)),fragile=len(set(weeks))<12,
                          mean=delta.mean(),**{k:stats.get(k) for k in ("low","high","omit_min","omit_max","p_raw")}))
    assert len(tests)==6
    adjusted = holm({r["test"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for r in tests:
        r["holm"] = adjusted[r["test"]] if r["p_raw"] is not None else None
    return metrics,tests


def reports(root):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    local(HERE/"../../decisions/2026-12-29-nhl-count-distribution-protocol.md",PROTOCOL)
    manifest = json.loads(local(HERE/"count_forward_fits.json",FITS))
    overlap = records(local(HERE/"count_forward_predictions.csv",manifest["prediction_sha256"]))
    master = count.inputs(root)[0]
    d = master[master.season_end.between(2022,2025)]
    assert len(d) == 5599 and (d.total_goals==d.home_goals+d.away_goals).all()
    with threadpool_limits(limits=1):
        official(d,local(HERE/"gs_v13_receipts.json",PINS["gs_v13_receipts.json"]))
        chronology(d)
        rows = predict(d,manifest,overlap)
        forecasts = table(rows)
        metrics,tests = evaluate(rows,d.set_index("game_id").total_goals)
    return {"rates":forecasts,"metrics":table(metrics),"tests":table(tests)}


if __name__ == "__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        path = HERE/f"count_distribution_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body, path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
