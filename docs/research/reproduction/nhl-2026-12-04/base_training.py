"""Audit historical input transformations and fit cutoffs. No odds or probability scoring."""
from collections import defaultdict
from datetime import datetime, timedelta
from io import BytesIO
from itertools import groupby
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

import champion_binary_audit as b
from v3_history_inputs import rating, team_fields, SCHEDULE, RAW, ZONE

MASTER = "outputs/nhl_rebuild_2025/NHL_DB_CLEAN_REBUILT_2025.csv"
FEATURE = "nhl_validation/model_nhl.py"
PINS = {
    MASTER: "9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f",
    SCHEDULE: RAW,
    FEATURE: "e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa",
    b.source.SCRIPT: "daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657",
    b.source.BASE: b.source.MEMBERS[b.source.BASE],
    b.NAME: b.MODEL,
}
V11 = "9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a"
WEEK = "dbc3f406002b335263827f31a8d2152bdf55b9b1302b3664518c20c9ae2c4464"
DRIVER = "eed55c8d3cc5211d613b04b950814b14ab6b89316850033126e6943ca5d70ce1"
AUDIT = "6a7ebdc3cb1b11cf2407a86bd9d66c495e948d11cf5fa9a3fc0832116b8d77d1"
WIN = "strength_diff rest_diff b2b_diff early playoff prior_missing".split()
MARGIN = WIN + "form_net_diff prior_strength_diff slope_diff".split()
TOTAL = "attack_total defense_total rest_total early playoff prior_missing".split()
ROLES = ["seed", "discovery_history", "selection", "validation_and_nomination", "inspected_holdout"]


def inputs(package, v11):
    with ZipFile(BytesIO(b.pin(package.read_bytes(), b.source.AUTHORITY))) as z:
        data = {k:b.pin(z.read(k), v) for k,v in PINS.items()}
    with ZipFile(BytesIO(b.pin(v11.read_bytes(), V11))) as z:
        week = b.pin(z.read("NHL_BETSHEET_AUTHORITY_V11/source_archives/NHL_WEEK8_NOV19_REPRODUCIBILITY.zip"), WEEK)
    with ZipFile(BytesIO(week)) as z:
        for key in (FEATURE, b.source.SCRIPT):
            assert z.read(key) == data[key]
        replay = b.pin(z.read("run_inseason_replay.py"), DRIVER).decode()
        audit = json.loads(b.pin(z.read("NHL_NOV19_WEEK8_SOURCE_AND_MODEL_AUDIT.json"), AUDIT))
        assert audit["frozen_model_sha256"] == b.MODEL and audit["base_model_2025_parity"]["n_2025"] == 1398
        for line in ("base2025=frozen['base_models'][2025]", "trainmask=training.season_end<2025",
                     "caldat=hist_base[hist_base.season_end<2025]"):
            assert line in replay.splitlines()
    meta = b.inspect(data[b.NAME])[0]
    assert meta["manifest"]["base_model_specs"] == {"winner_C":.1, "ridge_alpha":10}
    assert set(meta["base_models"]) == set(range(2021,2026))
    return (meta["base_models"], json.loads(data[SCHEDULE]),
            pd.read_csv(BytesIO(data[MASTER])), pd.read_csv(BytesIO(data[b.source.BASE])))


def warmup(games):
    teams = sorted({g[s+"_team_abbr"] for s in ("home","away") for g in games})
    past, snapshots, regular, rows = defaultdict(list), [], [], []
    for day, block in groupby(games, key=lambda g:g["day"]):
        slate = list(block)
        rates = rating(regular, teams, np.zeros(len(teams)))
        lag = next((v for dt,v in reversed(snapshots) if dt <= day-timedelta(days=7)), None)
        for g in slate:
            r = dict(game_id=g["game_id"], season_end=2020, date=day.isoformat(), game_type=g["game_type"],
                     season_week=1+(day-games[0]["day"]).days//7, home_goals=g["home_score"], away_goals=g["away_score"])
            for s in ("home","away"):
                team = g[s+"_team_abbr"]
                fields = team_fields(past[team],day)
                fields.update(abbr=team, pregame_srs=rates[team], prior_season_srs=None,
                              srs_slope_7d=rates[team]-lag[team] if lag else None)
                r.update({s+"_"+k:v for k,v in fields.items()})
            rows.append(r)
        snapshots.append((day,rates))
        for g in slate:
            for s,o in (("home","away"), ("away","home")):
                past[g[s+"_team_abbr"]].append((day,g[s+"_score"],g[o+"_score"]))
            if g["game_type"]=="R":
                regular.append(g)
    return pd.DataFrame(rows).dropna(axis=1,how='all')


def prepare(raw, clean, saved):
    games = []
    prior = defaultdict(list)
    for g in raw:
        if not (2020 <= g["season"] <= 2025 and g["game_type"] in ("R","P") and g["game_state"] in ("OFF","FINAL")):
            continue
        assert None not in (g["home_score"],g["away_score"])
        games.append(dict(g, day=datetime.fromisoformat(g["game_time"]).astimezone(ZONE).date()))
        if g["game_type"]=="R" and g["season"]<2025:
            for s,o in (("home","away"), ("away","home")):
                prior[g["season"],g[s+"_team_abbr"]].append((g[s+"_score"],g[o+"_score"]))
    games.sort(key=lambda g:(g["day"],g["game_id"]))
    rates = {k:np.mean(v,axis=0) for k,v in prior.items()}
    first = warmup([g for g in games if g["season"]==2020])
    data = pd.concat([first,clean],ignore_index=True).sort_values(["date","game_id"]).reset_index(drop=True)
    assert data.game_id.is_unique and len(data)==len(games)
    assert data.groupby("season_end").size().tolist()==[1200,952,1401,1400,1400,1398]
    for field,key in (("game_id","game_id"),("season_end","season"),("game_type","game_type"),
                      ("home_abbr","home_team_abbr"),("away_abbr","away_team_abbr"),
                      ("home_goals","home_score"),("away_goals","away_score")):
        assert data[field].tolist()==[g[key] for g in games],field
    assert data.date.tolist()==[g["day"].isoformat() for g in games]
    for s in ("home","away"):
        hist = data[s+"_history_through"]
        assert (hist.isna() | (hist < data.date)).all()
    delta = data.home_goals-data.away_goals
    assert delta.ne(0).all()
    use = data.season_end.gt(2020)
    assert saved.game_id.is_unique and saved.game_id.tolist()==data.loc[use,"game_id"].tolist()
    for col,val in (("home_win",delta.gt(0).astype(int)),("home_goal_margin",delta),
                    ("total_goals",data.home_goals+data.away_goals)):
        assert np.array_equal(data.loc[use,col],val[use]) and np.array_equal(saved[col],val[use])
        data[col] = val
    return data, rates


def features(data,rates):
    early = data.analysis_week.fillna(data.season_week).between(1,7) & data.game_type.ne("P")
    x = pd.DataFrame(index=data.index)
    missing = np.zeros(len(data),bool)
    for side in ("home","away"):
        s = side+"_"
        keys = [(y-1, "ARI" if t=="UTA" else t) for y,t in zip(data.season_end,data[s+"abbr"])]
        missing |= np.array([k not in rates for k in keys])
        gf,ga = np.array([rates.get(k,(3.,3.)) for k in keys]).T
        x[s+"prior_strength"] = data[s+"prior_season_srs"].fillna(0.)
        x[s+"strength"] = data[s+"pregame_srs"].mask(early,x[s+"prior_strength"])
        x[s+"slope"] = data[s+"srs_slope_7d"].fillna(0.).mask(early,0.)
        x[s+"rest"] = data[s+"days_since_game"].fillna(3.).clip(1,5)
        x[s+"b2b"] = data[s+"back_to_back"].fillna(0.)
        for stat,v in (("gf",gf),("ga",ga)):
            x[s+stat] = data[s+stat+"_last10"].mask(early).fillna(pd.Series(v,index=data.index))
    for f in ("strength","prior_strength","slope","rest","b2b"):
        x[f+"_diff"] = x["home_"+f]-x["away_"+f]
    x["form_net_diff"] = x.home_gf-x.home_ga-x.away_gf+x.away_ga
    x["attack_total"] = x.home_gf+x.away_gf
    x["defense_total"] = x.home_ga+x.away_ga
    x["rest_total"] = x.home_rest+x.away_rest
    x["early"],x["playoff"],x["prior_missing"] = early, data.game_type.eq("P"), missing
    assert x.shape[1]==26 and np.isfinite(x.astype(float)).all().all()
    return x.astype(float)

def check(actual, expected, tolerance=1e-8):
    a,e = np.asarray(actual,float),np.asarray(expected,float)
    assert a.shape==e.shape and a.size
    error = abs(a-e).max()
    assert error <= tolerance, error
    return error


def vector(record):
    _,shape,dtype,order,payload = record.state
    assert dtype.args[0]=="f8" and dtype.state[1]=="<" and not order
    return np.frombuffer(payload,dtype="<f8").reshape(shape)


def count(record):
    dtype,payload = record.args
    assert dtype.args[0]=="f8" and dtype.state[1]=="<" and len(payload)==8
    n = np.frombuffer(payload,dtype="<f8")[0]
    assert np.isfinite(n) and int(n)==n and n>0
    return int(n)


def scale(values):
    mu = values.mean(axis=0)
    var = values.var(axis=0)
    return mu,var,np.where(var>0,np.sqrt(var),1.)


def winner(model, x, train, target, labels):
    assert [model[k+"_features"] for k in ("winner","margin","total")]==[WIN,MARGIN,TOTAL]
    steps = model["winner"].state["steps"]
    assert [s for s,m in steps]==["standardscaler","logisticregression"]
    scaler,lr = [m.state for s,m in steps]
    assert scaler["feature_names_in_"].state[-1]==WIN and count(scaler["n_samples_seen_"])==train.sum()
    assert scaler["with_mean"] and scaler["with_std"]
    a = x.loc[train,WIN].to_numpy()
    mu,var,sd = scale(a)
    error = max(check(v,vector(scaler[k]),1e-10) for k,v in (("mean_",mu),("var_",var),("scale_",sd)))
    negative = abs(x.loc[train|target,WIN].mean().to_numpy()-vector(scaler["mean_"])).max()
    assert negative > 1e-6
    assert (lr["C"],lr["max_iter"],lr["tol"],lr["solver"],lr["class_weight"])==(.1,2000,.0001,"lbfgs",None)
    fit = LogisticRegression(C=.1,max_iter=2000).fit((a-mu)/sd, labels[train])
    diff = max(check(fit.coef_,vector(lr["coef_"])),check(fit.intercept_,vector(lr["intercept_"])))
    return error,diff,negative


def ridge(a,y,test):
    mu,_,sd = scale(a)
    z = (a-mu)/sd
    beta = np.linalg.solve(z.T@z+10*np.eye(z.shape[1]),z.T@(y-y.mean()))
    return y.mean()+((test-mu)/sd)@beta, y-y.mean()-z@beta


def chronology(data, saved, year):
    train,target = data.season_end.lt(year),data.season_end.eq(year)
    assert data.loc[train,"date"].max() < data.loc[target,"date"].min()
    fold = saved.loc[saved.season_end==year]
    assert fold.game_id.tolist()==data.loc[target,"game_id"].tolist()
    assert fold.base_fit_through_season.eq(year-1).all()
    if year==2021:
        assert fold.base_calibration_through_season.isna().all()
        assert fold.base_home_probability_raw.equals(fold.base_home_probability)
    else:
        assert fold.base_calibration_through_season.eq(year-1).all()
    return train,target,fold



def calibration(saved, fold, year):
    # Infer the affine map from already archived logits. Never issue probabilities.
    if year==2021:
        return ""
    prior = saved[saved.season_end<year]
    def log_odds(values):
        assert values.between(0,1,inclusive="neither").all()
        return np.log(values/(1-values)).to_numpy()
    history = log_odds(prior.base_home_probability_raw.clip(.001,.999))
    refit = LogisticRegression(C=10,max_iter=2000).fit(history[:,None],prior.home_win)
    raw = log_odds(fold.base_home_probability_raw.clip(.001,.999))
    design = np.column_stack([np.ones(len(fold)),raw])
    implied,_,rank,_ = np.linalg.lstsq(design,log_odds(fold.base_home_probability),rcond=None)
    assert rank==2
    check(design@implied,log_odds(fold.base_home_probability))
    return f"{check(implied,[refit.intercept_[0],refit.coef_[0,0]],1e-7):.3g}"

def audit(package,v11):
    if not __debug__:
        raise RuntimeError("Assertions required")
    models,raw,clean,saved = inputs(package,v11)
    data,rates = prepare(raw,clean,saved)
    x = features(data,rates)
    summaries,details = [],[]
    history = defaultdict(list)
    for year,role in enumerate(ROLES,2021):
        m = models[year]
        train,target,fold = chronology(data,saved,year)
        feature_error = check(x.loc[target],fold[x.columns])
        err,coef,neg = winner(m,x,train,target,data.home_win)
        previous = int(saved.season_end.lt(year).sum())
        summaries.append(dict(key=year,role=role,fit_through=year-1,last_fit_date=data.loc[train,"date"].max(),
            first_target_date=fold.date.min(),fit_games=train.sum(),fit_regular=(train & data.game_type.eq("R")).sum(),
            fit_postseason=(train & data.game_type.eq("P")).sum(),ml_calibration_n=previous,
            ml_calibration_parameter_gap=calibration(saved,fold,year),
            elapsed_week_switches=int((target & data.game_type.eq("R") &
                (data.season_week.between(1,7)!=x.early.astype(bool))).sum()),
            target_games=target.sum(),target_postseason=int(x.loc[target,"playoff"].sum()),
            target_early=int(x.loc[target,"early"].sum()),target_prior_missing=int(x.loc[target,"prior_missing"].sum()),
            feature_checks=fold.shape[0]*len(x.columns),feature_max_abs=f"{feature_error:.3g}",
            scaler_max_abs=f"{err:.3g}",winner_parameter_max_abs=f"{coef:.3g}",including_target_mean_gap=f"{neg:.6g}"))
        for outcome,cols,label in (("home_goal_margin",MARGIN,"margin"),("total_goals",TOTAL,"total")):
            raw_fit,warm = ridge(x.loc[train,cols].to_numpy(),data.loc[train,outcome].to_numpy(),
                                 x.loc[target,cols].to_numpy())
            residual = np.concatenate(history[outcome]) if previous else warm
            assert len(residual)==(previous or 1200)
            param = m["parameters"][outcome]
            bias,sd = residual.mean(),residual.std(ddof=1)
            par_error = check([bias,sd],[param["bias"],param["sd"]],1e-10)
            shifted = raw_fit+bias
            if label=="total":
                shifted = np.maximum(.1,shifted)
            raw_error = check(raw_fit,fold["raw_"+outcome+"_forecast"])
            adj_error = check(shifted,fold[label+"_forecast"])
            check(np.full(len(fold),sd),fold[label+"_sd"])
            details.append(dict(key=year,outcome=outcome,residual_method="earlier_folds" if previous else "warmup_in_sample",
                residual_n=len(residual),bias=f"{bias:.9f}",sd=f"{sd:.9f}",parameter_error=f"{par_error:.3g}",
                raw_error=f"{raw_error:.3g}",adjusted_error=f"{adj_error:.3g}"))
            if year<2025:
                history[outcome].append(fold[outcome].to_numpy()-raw_fit)
    return {"folds":b.render(summaries),"residuals":b.render(details)}


if __name__=="__main__":
    with threadpool_limits(1):
        for key,body in audit(Path(sys.argv[1]),Path(sys.argv[2])).items():
            if "--save" in sys.argv:
                b.write_once("base_training_"+key,body)
            else:
                print(body,b.digest(body.encode()))
