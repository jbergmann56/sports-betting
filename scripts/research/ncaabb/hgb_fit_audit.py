"""In-memory reconstruction of historical V4 Total HGB calibration. No model writes."""
import hashlib
import zipfile

import joblib
import numpy as np
import pandas as pd
from scipy.special import logit
from sklearn.base import clone

from legacy_models.ncaabb_v4 import ncaabb_models as n


def audit(package, root):
    def require(ok):
        if not ok:
            raise ValueError("HGB evidence check failed")

    sha = lambda b: hashlib.sha256(b).hexdigest()
    require(sha(package.read_bytes()) == "e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c")
    folder = root / "legacy_models/ncaabb_v4"
    h = "HistGradientBoosting"
    with zipfile.ZipFile(package) as z:
        for name in ("ncaabb_models.py", "build_matchup_model.py"):
            require(z.read("code/" + name) == (folder / name).read_bytes())
        refs = {}
        for year, label in [(2024, "FROZEN_2025"), (2025, "PRODUCTION_CANDIDATE")]:
            file = "NCAABB_V4_" + label + ".joblib"
            require(z.read("models/" + file) == (folder / file).read_bytes())
            refs[year] = joblib.load(folder / file)["markets"]["Total"]["calibrators"][h]

        def read(name):
            return pd.read_csv(z.open("training_cache/" + name + ".csv"), low_memory=False,
                               dtype={"game_id": str})

        d = read("NCAABB_DB_CLEAN_REBUILT_2021_2025")
        a = read("TOTAL_CORE_OUT_OF_FOLD")
        w = read("NCAABB_WALK_FORWARD_PREDICTIONS")
    d = d[n.market_mask(d, "Total")].copy()
    w = w[w.market.eq("Total")].set_index("game_id")
    require(d.game_id.is_unique and a.game_id.is_unique and w.index.is_unique)
    require(set(d.loc[d.game_date >= "2021-02-07", "game_id"]) == set(a.game_id))
    require(set(w.index) == set(a.loc[a.season >= 2022, "game_id"]))
    require((pd.to_datetime(d.total_snapshot_utc, utc=True, format="mixed") <
             pd.to_datetime(d.start_time_utc, utc=True, format="mixed")).all())
    require(n.boolean(d, "pregame_no_future_results").all())
    require((d.rating_max_result_date.isna() | (d.rating_max_result_date < d.game_date)).all())
    y, push = n.targets(d, "Total")
    d["target"], d["push"] = y, push
    a = a.merge(d[["game_id", "season", "game_date", "target", "push"]],
                on=["game_id", "season", "game_date"], validate="one_to_one", how="left")
    require(a.push.eq(a.pushed).all() and a.target.equals(a.y))
    a["raw"] = a["raw_" + h]
    require(a.raw.between(0, 1, inclusive="neither").all())
    rows, differences = [], []

    def fit(g, tight=False):
        cal = n.fit_calibrator(g.raw.to_numpy(), g.y.to_numpy(), h)
        if tight:
            t = g.dropna(subset=["y"])
            cal = clone(cal).set_params(tol=1e-12).fit(logit(t.raw.to_numpy())[:, None], t.y.astype(int))
        return cal

    def params(c):
        return np.array([c.intercept_[0], c.coef_[0, 0]])

    for year, g in a.groupby("season"):
        train = d[d.game_date < g.game_date.min()]
        test = d.set_index("game_id").loc[g.game_id].reset_index()
        base = n.fit_base(train, "Total", h)
        raw_error = abs(n.predict_base(base, test, "Total") - g.raw.to_numpy()).max()
        require(raw_error <= 1e-9)
        hist = a[a.season <= year]
        c = fit(hist)
        row = dict(season=year, start=g.game_date.min(), end=g.game_date.max(), train=len(train),
                   games=len(g), pushes=int(g.pushed.sum()), decisions=g.y.count(), overs=int(g.y.sum()),
                   raw_max_error=raw_error, raw_sd=g.raw.std(ddof=0), season_slope=params(fit(g))[1],
                   cumulative_intercept=params(c)[0], cumulative_slope=params(c)[1],
                   tighter_slope=params(fit(hist, True))[1], iterations=c.n_iter_[0])
        if year in refs:
            row["parameter_error"] = abs(params(c)-params(refs[year])).max()
            require(row["parameter_error"] <= 1e-9)
        if year >= 2022:
            previous = a[a.season < year]
            pred = n.calibrate(fit(previous), g.raw)
            row["walk_error"] = abs(w.loc[g.game_id, "p_"+h].to_numpy()-pred).max()
            require(row["walk_error"] <= 1e-9)
            losses = {}
            for key, p in (("raw", g.raw.to_numpy()), ("prior_fit", pred),
                           ("tight", n.calibrate(fit(previous, True), g.raw)),
                           ("rate", np.full(len(g), previous.y.mean())),
                           ("half", np.full(len(g), .5))):
                valid = g.y.notna().to_numpy()
                p, truth = p[valid], g.y.to_numpy()[valid]
                losses[key] = (p-truth)**2
                row[key+"_brier"] = np.mean((p-truth)**2)
                row[key+"_logloss"] = -np.mean(truth*np.log(p)+(1-truth)*np.log1p(-p))
            block = pd.DataFrame(losses)
            block["date"] = g.game_date.to_numpy()[valid]
            differences.append(block)
        rows.append(row)
    detail = pd.DataFrame(rows)
    losses = pd.concat(differences, ignore_index=True)
    names = list(losses.columns[:-1])
    daily = losses.groupby("date")[names].sum()
    counts = losses.groupby("date").size().to_numpy()
    rng = np.random.default_rng(27052025)
    samples = []
    for _ in range(100):
        draws = rng.integers(0, len(counts), (100, len(counts)))
        samples.append(daily.to_numpy()[draws].sum(axis=1)/counts[draws].sum(axis=1)[:, None])
    samples = np.concatenate(samples)
    contrast = samples - samples[:, [names.index("prior_fit")]]
    summary = []
    for j, name in enumerate(names):
        lo, hi = np.quantile(contrast[:, j], [.025, .975])
        brier = losses[name].mean()
        ll = np.average(detail[name+"_logloss"].iloc[1:], weights=detail.decisions.iloc[1:])
        summary.append(dict(method=name, dates=len(counts), decisions=len(losses), brier=brier,
                            logloss=ll, delta=brier-losses.prior_fit.mean(), low=lo, high=hi))
    return detail, pd.DataFrame(summary)
