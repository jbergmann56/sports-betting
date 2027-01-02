"""V4 Total retrospective stopping controls and prior-only calibration windows."""
import hashlib
import zipfile
import numpy as np
import pandas as pd
from sklearn.base import clone
from legacy_models.ncaabb_v4 import ncaabb_models as n


def compare(package):
    def check(ok):
        if not ok:
            raise ValueError("Stopping comparison evidence mismatch")

    check(hashlib.sha256(package.read_bytes()).hexdigest() ==
          "e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c")
    with zipfile.ZipFile(package) as z:
        def read(name):
            return pd.read_csv(z.open("training_cache/" + name + ".csv"),
                               low_memory=False, dtype={"game_id": str})
        d = read("NCAABB_DB_CLEAN_REBUILT_2021_2025")
        a = read("TOTAL_CORE_OUT_OF_FOLD")
        w = read("NCAABB_WALK_FORWARD_PREDICTIONS")
    w = w[w.market.eq("Total")].set_index("game_id")
    d = d[n.market_mask(d, "Total")].copy()
    check(d.game_id.is_unique and a.game_id.is_unique and w.index.is_unique)
    check((pd.to_datetime(d.total_snapshot_utc, utc=True, format="mixed") <
           pd.to_datetime(d.start_time_utc, utc=True, format="mixed")).all())
    check(n.boolean(d, "pregame_no_future_results").all())
    check((d.rating_max_result_date.isna() | (d.rating_max_result_date < d.game_date)).all())
    d["y"] = n.targets(d, "Total")[0]
    h = "HistGradientBoosting"
    folds, meta = [], {}
    for year, g in a.groupby("season"):
        train = d[(d.game_date < g.game_date.min()) & d.y.notna()]
        test = d.set_index("game_id").loc[g.game_id].reset_index()
        check(test.y.equals(g.y.reset_index(drop=True)) and test.season.eq(year).all())
        base = n.fit_base(train, "Total", h)
        pipe = base["estimator"]
        it = pipe[-1].n_iter_
        active = pipe[-1].do_early_stopping_
        meta[str(year)] = len(train), int(active), it
        raw = n.predict_base(base, test, "Total")
        check(np.max(abs(raw-g["raw_"+h].to_numpy())) < 1e-9)
        x = n.feature_table(train, "Total")
        xt = n.feature_table(test, "Total")

        def control(holdout):
            fitted = clone(pipe)
            fitted[-1].set_params(early_stopping=holdout, n_iter_no_change=161)
            fitted.fit(x, train.y.astype(int))
            check(fitted[-1].n_iter_ == 160)
            stages = fitted[-1].staged_predict_proba(fitted[0].transform(xt))
            return [p[:, 1] for j, p in enumerate(stages, 1) if j in (it, 160)]

        full = control(False)
        split = control(True) if active else full
        check(np.max(abs(split[0]-raw)) < 1e-9)
        reg = np.where(n.week_early(test), "early",
                       np.where(n.boolean(test, "model_postseason"), "postseason", "established"))
        folds.append(pd.DataFrame(dict(year=year, date=test.game_date, game=test.game_id,
                                       regime=reg, y=test.y, auto=raw, matched=full[0],
                                       full160=full[-1], split160=split[-1])))
    data = pd.concat(folds, ignore_index=True)
    check(len(data) == 22697 and data.game.is_unique)
    evaluation = []
    for year in range(2022, 2026):
        hist = data[data.year < year]
        block = data[data.year == year].copy()
        for name, col, span in [("archived", "auto", 5), ("recent1", "auto", 1),
                                ("recent2", "auto", 2), ("full_cal", "full160", 5)]:
            prior = hist[hist.year >= year-span]
            cal = n.fit_calibrator(prior[col].to_numpy(), prior.y.to_numpy(), h)
            block[name] = n.calibrate(cal, block[col].to_numpy())
        check(np.max(abs(block.archived.to_numpy()-w.loc[block.game, "p_"+h].to_numpy())) < 1e-9)
        block["rate"] = hist.y.mean()
        evaluation.append(block.dropna(subset=["y"]))
    all_games = pd.concat(evaluation, ignore_index=True)
    check(len(all_games) == 21356)
    rows = []
    for season, games in [(str(g.year.iloc[0]), g) for g in evaluation]+[("pooled", all_games)]:
        for scope, subset in [("all", games), *games.groupby("regime")]:
            y = subset.y.to_numpy()
            for key in ("auto","matched","full160","split160","archived","recent1","recent2","full_cal","rate"):
                p = subset[key].to_numpy()
                check(((p > 0) & (p < 1)).all())
                rows.append((season, scope, key, *meta.get(season, (None,)*3), len(y),
                             y.mean(), p.std(), ((p-y)**2).mean(),
                             -(y*np.log(p)+(1-y)*np.log1p(-p)).mean()))
    contrasts = []
    rng = np.random.default_rng(27052025)
    for first, reference, methods in [(2024, "auto", ["full160", "matched", "split160"]),
                                      (2022, "archived", ["recent1", "recent2", "full_cal", "rate"])]:
        g = all_games[all_games.year >= first]
        losses = g[methods].sub(g.y, axis=0).pow(2).sub((g[reference]-g.y)**2, axis=0)
        daily = losses.groupby(g.date).sum()
        counts = g.groupby("date").size().to_numpy()
        draws = []
        for _ in range(100):
            idx = rng.integers(0, len(counts), (100, len(counts)))
            draws.append(daily.to_numpy()[idx].sum(axis=1)/counts[idx].sum(axis=1)[:, None])
        low, high = np.quantile(np.concatenate(draws), [.025, .975], axis=0)
        for i, key in enumerate(methods):
            contrasts.append((first, reference, key, len(g), len(counts), losses[key].mean(), low[i], high[i]))
    paired = pd.DataFrame(contrasts, columns="first reference method n dates delta lower upper".split())
    return paired, pd.DataFrame(rows, columns=("season scope method train_n auto_active auto_iterations "
                                       "n over_rate sd brier logloss").split())
