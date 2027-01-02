"""Numerical identification of historical V3 paths. No outcome grading or issuance."""
import ast
import csv
import hashlib
import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit, logit
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from ml_pl_editions_replay import ROOT, V3, V3_HASH, implied
from v3_ml_cell_replay import MANIFEST, PINS, WALK

SIMPLE = "strength_diff rest_diff b2b_diff form_net_diff early playoff prior_missing".split()
OFFSET = SIMPLE[:-1] + ["prior_strength_diff", "slope_diff", "base_home_probability",
                        "market_disagreement", "anchor_logit"]
RAW = "nhl_validation/data/raw/modern_nhl_schedule.json"
SOURCES = {
    "model": ("e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa", {"features", "prior_stats"}),
    "segment": ("daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657", {"warmup_2020"}),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def historical_features(package, manifest, master):
    """Only the reviewed feature functions already used by base_fold_replay."""
    pin = json.loads((ROOT.parents[1] / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    if digest(package.read_bytes()) != pin["package_sha256"]:
        raise ValueError("Unexpected feature archive")
    ns = {"pd": pd, "np": np}
    with ZipFile(package) as archive:
        raw = archive.read(RAW)
        if digest(raw) != manifest["raw_sha256"]:
            raise ValueError("Unexpected schedule")
        raw = [g for g in json.loads(raw) if g["season"] < 2025]
        for module, (expected, names) in SOURCES.items():
            source = archive.read(f"nhl_validation/{module}_nhl.py")
            if digest(source) != expected:
                raise ValueError("Unreviewed feature source")
            defs = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in names]
            if {n.name for n in defs} != names:
                raise ValueError("Feature function missing")
            exec(compile(ast.Module(body=defs, type_ignores=[]), module, "exec"), ns)
    stats = ns["prior_stats"](raw)
    warm = ns["warmup_2020"](raw)
    assert len(warm) == 1200 and set(warm.season_end) == {2020}
    wx = ns["features"](warm, stats)
    x = ns["features"](master, stats)
    wx.index = warm.index = warm.game_id
    x.index = master.game_id
    return warm, wx, x


def verify_dates(master):
    games = pd.concat([pd.DataFrame(dict(game=master.game_id, date=master.date, year=master.season_end,
                                        team=master[s + "_abbr"], previous=master[s + "_history_through"]))
                       for s in ("away", "home")]).sort_values(["date", "game"])
    assert games.team.notna().all() and not games.duplicated(["team", "date"]).any()
    actual = games.groupby(["team", "year"]).date.shift().fillna("")
    assert (actual == games.previous.fillna("")).all() and (actual < games.date).all()
    return int((actual == "").sum())


def load(folder, direct, package):
    for filename in (MANIFEST, WALK):
        if digest((folder / filename).read_bytes()) != PINS[filename]:
            raise ValueError("Unexpected V3 reference")
    manifest = json.loads((folder / MANIFEST).read_text())
    with ZipFile(direct) as archive:
        raw = archive.read(V3)
        assert digest(raw) == V3_HASH == manifest["master_sha256"]
        m = pd.read_csv(io.BytesIO(raw), low_memory=False).sort_values(["date", "game_id"]).reset_index(drop=True)
    assert len(m) == 6551 and m.game_id.is_unique
    assert verify_dates(m) == 159
    # Only earlier seasons can supply labels. Features use pregames and prior-year summaries.
    warm, wx, x = historical_features(package, manifest, m.drop(columns=["home_win", "away_goals", "home_goals"]))
    m = m.set_index("game_id")
    predictors = pd.concat([wx, x])
    years = pd.concat([warm.season_end, m.season_end])
    labels = pd.concat([warm.home_win, m.loc[m.season_end < 2025, "home_win"]])
    assert labels.index.is_unique and set(labels.index) == set(years[years < 2025].index)
    counts = {}
    for year in range(2021, 2026):
        prior = predictors.loc[years < year, SIMPLE]
        test = x.index[m.season_end == year]
        counts[year] = len(prior)
        scaler = StandardScaler()
        lr = LogisticRegression(C=.1, max_iter=2000).fit(scaler.fit_transform(prior), labels.loc[prior.index])
        x.loc[test, "base_home_probability"] = lr.predict_proba(scaler.transform(x.loc[test, SIMPLE]))[:, 1]
    z = x[m.ml_eligible == 1].copy()
    home = m.loc[z.index, "ml_home"].map(implied)
    away = m.loc[z.index, "ml_away"].map(implied)
    z["anchor"] = home / (home + away)
    z["market_disagreement"] = z.base_home_probability - z.anchor
    z["anchor_logit"] = logit(z.anchor)
    reference = pd.read_csv(folder / WALK, usecols=["game_id", "season_end", "prediction_fit_through_season",
                            *z.columns, "BaseStructural_probability", "OffsetLinear_probability",
                            "MarketIsotonic_probability", "MarketPlatt_probability"]).set_index("game_id")
    z["year"] = m.season_end
    assert len(z) == 6545 and reference.index.is_unique and set(reference.index) == set(z.index[z.year > 2021])
    return z, labels, counts, reference


def offset(train, target, test):
    scaler = StandardScaler()
    x = np.c_[np.ones(len(train)), scaler.fit_transform(train[OFFSET])]
    anchor = train.anchor_logit.to_numpy()

    def loss(b):
        linear = anchor + x @ b
        value = np.sum(np.logaddexp(0, linear) - target * linear) + 50 * np.sum(b ** 2)
        return value, x.T @ (expit(linear) - target) + 100 * b

    fit = minimize(loss, np.zeros(x.shape[1]), method="L-BFGS-B", jac=True,
                   options={"maxiter": 500, "ftol": 2.220446049250313e-9})
    if not fit.success:
        raise ValueError(fit.message)
    design = np.c_[np.ones(len(test)), scaler.transform(test[OFFSET])]
    return expit(test.anchor_logit.to_numpy() + design @ fit.x), fit.nit


def replay(folder, direct, package):
    z, labels, counts, reference = load(folder, direct, package)
    for year in range(2022, 2026):
        train, test = z[z.year < year], z[z.year == year]
        assert train.year.max() < year and set(train.index).isdisjoint(test.index)
        target = labels.loc[train.index].to_numpy()
        projections, iterations = offset(train, target, test)
        iso = IsotonicRegression(y_min=.01, y_max=.99, out_of_bounds="clip").fit(train.anchor, target)
        platt = LogisticRegression(C=10, max_iter=2000).fit(train[["anchor_logit"]], target)
        estimates = dict(BaseStructural=test.base_home_probability.to_numpy(), OffsetLinear=projections,
                         MarketIsotonic=iso.predict(test.anchor),
                         MarketPlatt=platt.predict_proba(test[["anchor_logit"]])[:, 1])
        ref = reference.loc[test.index]
        assert (ref.season_end == year).all() and (ref.prediction_fit_through_season == year - 1).all()
        fields = [col for col in test if col != "year"]
        error = np.max(np.abs(test[fields].to_numpy() - ref[fields].to_numpy()))
        assert error < 1e-8
        report = dict(season_end=year, fit_through=year - 1, structural_train=counts[year],
                      paired_train=len(train), predictions_per_path=len(test), offset_iterations=iterations,
                      feature_columns=len(fields), feature_max_error=f"{error:.10g}")
        for name, values in estimates.items():
            delta = np.abs(values - ref[name + "_probability"].to_numpy())
            if not np.all(delta < 1e-8):
                raise ValueError((year, name, delta.max()))
            report[name + "_max_error"] = f"{delta.max():.10g}"
        yield report


if __name__ == "__main__":
    results = list(replay(*map(Path, sys.argv[1:])))
    writer = csv.DictWriter(sys.stdout, fieldnames=results[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(results)
