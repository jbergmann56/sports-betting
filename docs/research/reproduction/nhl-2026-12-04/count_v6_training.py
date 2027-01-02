"""Reconcile V15 Count V6 training and the separate seasonal calibration sample.

Research reproduction only. No executable archive members, price reconstruction,
saved estimators, current predictions or native holdout outcomes.
"""
import hashlib
import io
import json
import struct
import zipfile

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from october_cohort import COUNT, freeze, render
from oct28_seasonal import FEATURES

AUTH = "GAMBLING_RECOVERED_AUTHORITIES_EXISTING_MODELS_20261117.zip"
PREFIX = "GAMBLING_RECOVERED_AUTHORITIES_20261117/original_archives/"
V13 = "956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91"
V15 = "6e082546c2f4e257a5edb33e86a978dcb46a0b0fd2311e10e82a06faecdbf850"
MASTER = "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"
UNIFIED = "dba15b68bfaaf36e8dfc4738e5d64ce00663e148b42f96d9ddb6ce628621054b"
OBSERVED = "b859ddcdd46f8cfd38774ec0ed8b25245aabb019293f33f6d301041634b15693"


def checked(body, pin):
    if hashlib.sha256(body).hexdigest() != pin:
        raise ValueError("source hash mismatch")
    return body


def inputs(root):
    with zipfile.ZipFile(root.parent/AUTH) as outer:
        v13 = checked(outer.read(PREFIX+"NHL_original_Day0_V13_history.zip"), V13)
        v15 = checked(outer.read(PREFIX+"NHL_original_V15_daily_scorer.zip"), V15)
    with zipfile.ZipFile(io.BytesIO(v13)) as z:
        raw = checked(z.read("NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv"), MASTER)
        master = pd.read_csv(io.BytesIO(raw), low_memory=False)
    with zipfile.ZipFile(io.BytesIO(v15)) as z:
        binary = checked(z.read("v15_frozen/V15_CONDITIONAL_COUNT_V6.joblib"), COUNT)
        raw = checked(z.read("final_data/UNIFIED_NHL_GAME_MASTER.csv"), UNIFIED)
        games = pd.read_csv(io.BytesIO(raw))
        raw = checked(z.read("final_data/OBSERVED_ONLY_MARKET_LEDGER.csv"), OBSERVED)
        labels = pd.read_csv(io.BytesIO(raw), usecols=["game_id","season_end","market","side"])
    files, _, _, _ = freeze(root)
    assert files["V15_CONDITIONAL_COUNT_V6.joblib"] == binary
    return (master, games, labels, binary, json.loads(files["FITTED_PARAMETERS_RESEARCH.json"]),
            json.loads(files["SEASONAL_SHADOW_PARAMETERS.json"]))


def frozen(binary):
    # Fixed byte layout applies exclusively to the verified artifact.
    checked(binary, COUNT)
    assert b"NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22" in binary
    fields = binary.split(b"feature_names",1)[1].split(b"poisson_regularization_alpha",1)[0]
    assert b"".join(b"\x8c"+bytes([len(k)])+k.encode()+b"\x94" for k in FEATURES) in fields
    count, = struct.unpack_from("<d",binary,binary.index(b"C\x08",binary.index(b"n_samples_seen_"))+2)
    assert count == 5599 and b"median" in binary and b"PoissonRegressor" in binary
    assert b"alpha\x94K\x0a" in binary and b"lbfgs" in binary and b"n_iter_\x94K\x09" in binary
    assert b"max_iter\x94M\xe8\x03" in binary
    tol, = struct.unpack_from(">d",binary,binary.index(b"tol\x94G")+5)
    assert tol == 1e-8
    imp, center, var, scale, weights = [np.array(struct.unpack_from("<12d", binary, offset))
                                       for offset in (640,992,1152,1312,2032)]
    intercept, = struct.unpack_from("<d",binary,binary.index(b"intercept_")+17)
    return np.column_stack([imp,center,var,scale]), np.r_[weights,intercept]


def build(d):
    assert d.game_id.is_unique and not d.duplicated(["date","away_abbr","home_abbr"]).any()
    assert (d.total_goals == d.away_goals+d.home_goals).all()
    assert ((d.game_type == "P") == d.is_postseason.astype(bool)).all()
    for side in ("away","home"):
        last = d[side+"_history_through"]
        assert (last.isna() | (last < d.date)).all()
    def matchup(a,b,n):
        return (d[f"{a}_gf_last{n}"] + d[f"{b}_ga_last{n}"])/2
    home = matchup("home","away",10)
    away = matchup("away","home",10)
    accel = matchup("home","away",5)+matchup("away","home",5)-home-away
    values = [home+away, accel, home, away, d.home_model_srs+d.away_model_srs,
              abs(d.home_model_srs-d.away_model_srs), d.home_days_since_game-d.away_days_since_game,
              d.home_back_to_back+d.away_back_to_back, d.analysis_week <= 7, d.is_postseason,
              d.day0_total_line, d.day0_fair_over_p]
    return pd.DataFrame(dict(zip(FEATURES,values,strict=True)),dtype=float)


def fit(x, y):
    med = x.median()
    filled = x.fillna(med)
    center, var = filled.mean(), filled.var(ddof=0)
    scale = np.sqrt(var)
    assert (scale>0).all() and np.isfinite(filled).all().all()
    z = ((filled-center)/scale).to_numpy()
    y = np.asarray(y,dtype=float)
    assert y.shape == (len(z),) and np.isfinite(y).all() and min(y)>=0

    def poisson(beta):
        eta = z@beta[:-1]+beta[-1]
        mu = np.exp(eta)
        err = mu-y
        return (np.mean(mu-y*eta)+5*np.dot(beta[:-1],beta[:-1]),
                np.r_[z.T@err/len(y)+10*beta[:-1],err.mean()])

    start = np.r_[np.zeros(z.shape[1]),np.log(y.mean())]
    result = minimize(poisson,start,jac=True,method="L-BFGS-B",
                      options=dict(maxiter=1000,gtol=1e-8,ftol=64*np.finfo(float).eps,maxls=50))
    assert result.success and np.isfinite(result.x).all()
    return np.column_stack([med,center,var,scale]), result.x, result.nit


def reconcile(d, games, labels):
    regular = d[(d.season_end>=2023)&(d.game_type=="R")]
    assert len(regular) == len(games) == 3936
    check = regular.merge(games,on="game_id",validate="one_to_one",suffixes=("_13","_15"))
    assert len(check) == len(regular) and not check.sportsbook_quote_timestamp_verified.any()
    for k in ("season_end","date","away_abbr","home_abbr","away_goals","home_goals"):
        assert (check[k+"_13"] == check[k+"_15"]).all()
    for k in ("home_days_since_game","away_days_since_game","home_pregame_srs","away_pregame_srs"):
        np.testing.assert_allclose(check[k+"_13"],check[k+"_15"],atol=1e-9,rtol=0,equal_nan=True)
    ml = labels[(labels.market=="ML") & labels.season_end.isin((2023,2024))]
    assert len(ml) == 5242 and not ml.duplicated(["game_id","side"]).any()
    assert set(ml.side) == {"home","away"} and ml.groupby("game_id").size().eq(2).all()
    candidate = regular[regular.season_end.isin((2023,2024)) & regular.market_away_no_vig.notna()]
    assert len(candidate) == 2621 and set(candidate.game_id) == set(ml.game_id)
    return candidate

def seasonal_checks(u, mu, old, seasonal):
    pars = {r["model"]:r for r in old["totals"] if r["model"].startswith(("T1_","T2_","T4_"))}
    scales = pars["T2_PREGAME_FEATURES"]["scaling"]
    trend = pars["T4_TEMPORAL_TREND"]["scaling"]
    early = seasonal["fits"][0]["scaling"]
    assert all(fit["trained"] == [2023,2024] and fit["tested"] == 2025 for fit in seasonal["fits"])
    assert all(fit["scaling"]["season_trend"] == trend["season_trend"] for fit in seasonal["fits"])
    assert scales["mu_center"] == trend["mu_center"] == seasonal["fits"][1]["scaling"]["mu_center"]
    assert early["early30"] == seasonal["fits"][1]["scaling"]["early30"]
    dates = pd.to_datetime(u.date)
    elapsed = (dates-dates.groupby(u.season_end).transform("min")).dt.days
    mean_target = 6+scales["mu_center"][0]
    lines = []

    def compare(label, a, b):
        lines.append(dict(check=label, reconstructed=float(a),target=float(b),
                          difference=float(a-b),matches=int(abs(a-b)<1e-10)))

    def moments(label, vals, target):
        compare(label+"_mean",vals.mean(),target[0])
        compare(label+"_sd",vals.std(ddof=0),target[1])

    moments("year",u.season_end-2023,trend["season_trend"])
    moments("SRS_home_minus_away",u.home_pregame_srs-u.away_pregame_srs,scales["srs_home_diff"])
    rest = (u.home_days_since_game-u.away_days_since_game).fillna(0)
    moments("rest_clipped_5",rest.clip(-5,5),scales["rest_home_diff"])
    moments("elapsed_le_30",(elapsed<=30).astype(float),early["early30"])
    compare("observed_goals",u.total_goals.sum(),len(u)*mean_target*pars["T1_GLOBAL_MEAN_SCALE"]["scale"])
    moments("control_rest_unclipped",rest,scales["rest_home_diff"])
    moments("control_elapsed_lt_30",(elapsed<30).astype(float),early["early30"])
    moments("control_V15_in_sample_mean_minus_6",mu-6,scales["mu_center"])
    return lines


def reports(root):
    if not __debug__:
        raise RuntimeError("assertions required")
    master,games,labels,binary,old,seasonal = inputs(root)
    stats, weights = frozen(binary)
    d = master[master.season_end.between(2022,2025)].copy()
    assert len(master) == 6551 and len(d) == 5599
    assert d.groupby("season_end").size().tolist() == [1401,1400,1400,1398]
    assert ((d.validation_role=="holdout_2025") == (d.season_end==2025)).all()
    x = build(d)
    recovered, beta, steps = fit(x,d.total_goals)
    np.testing.assert_allclose(recovered,stats,atol=1e-10,rtol=0)
    np.testing.assert_allclose(beta,weights,atol=1e-9,rtol=0)
    assert steps == 9
    select = d.season_end<2025
    control, truncated, _ = fit(x[select],d.loc[select,"total_goals"])
    assert len(d[select]) == 4201 and np.max(abs(control-stats))>1e-4
    u = reconcile(d,games,labels)
    # Check training moments only. No out-of-sample interpretation or pricing.
    z = (x.loc[u.index].fillna(x.median()).to_numpy()-stats[:,1])/stats[:,3]
    mu = np.exp(z@weights[:-1]+weights[-1])
    diagnostics = seasonal_checks(u,mu,old,seasonal)
    rows = []
    for j,k in enumerate(FEATURES+("intercept",)):
        row = dict(feature=k,missing=int(x[k].isna().sum()) if k in x else 0)
        for i,field in enumerate(("median","mean","variance","sd")):
            row[field+"_abs_error"] = abs(stats[j,i]-recovered[j,i]) if j<len(FEATURES) else ""
        row["coefficient_abs_error"] = abs(beta[j]-weights[j])
        row["excluding_2025_coefficient_abs_error"] = abs(truncated[j]-weights[j])
        row["excluding_2025_mean_abs_error"] = abs(stats[j,1]-control[j,1]) if j<len(FEATURES) else ""
        rows.append(row)
    coverage = []
    for yr,g in d.groupby("season_end"):
        candidate = g.game_id.isin(u.game_id)
        coverage.append(dict(season_end=yr,first=g.date.min(),last=g.date.max(),
                             role=g.validation_role.unique().item(),games=len(g),
                             postseason=int(g.is_postseason.sum()),imputed_games=int(x.loc[g.index].isna().any(axis=1).sum()),
                             observed=int((g.day0_market_class=="observed").sum()),
                             hybrid=int((g.day0_market_class=="hybrid").sum()),
                             inferred=int((g.day0_market_class=="model_inferred").sum()),
                             seasonal_candidate=int(candidate.sum()),
                             candidate_inferred=int((candidate & (g.day0_market_class=="model_inferred")).sum())))
    ids = d[["game_id","season_end","date","game_type","validation_role","day0_market_class"]].copy()
    ids["v15_count_fit_replay"] = 1
    ids["seasonal_candidate"] = d.game_id.isin(u.game_id).astype(int)
    ids["imputed_features"] = x.isna().sum(axis=1)
    return {"count_v6_fit_errors.csv":render(rows),"count_v6_coverage.csv":render(coverage),
            "seasonal_fit_checks.csv":render(diagnostics),
            "count_v6_fit_membership.csv":ids.to_csv(index=False,lineterminator="\n")}
