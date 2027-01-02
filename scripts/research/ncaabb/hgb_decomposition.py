"""A11-R3. V4 historical Brier attribution, with forecasts and fits fixed."""
import numpy as np
import pandas as pd

from scripts.research.ncaabb.hgb_regime import forecasts, losses, require, sensitivity


def prepare(x):
    # Cell mean is an attribution device, unavailable before a season.
    cell = x.groupby(["season", "regime"])
    x = x.assign(center=cell.archived.transform("mean"), observed=cell.y.transform("mean"))
    for year in range(2023, 2026):
        h = x[x.season < year]
        mask = x.season.eq(year)
        require(h.game_date.max() < x.loc[mask, "game_date"].min(), "history")
        x.loc[mask, "specific22"] = x.loc[mask, "regime"].map(h.groupby("regime").y.mean())
        x.loc[mask, "global22"] = h.y.mean()
    require(x.specific22.notna().equals(x.season.ge(2023)), "missing regime history")
    return x


def analyze(package):
    x = prepare(forecasts(package))
    rng = np.random.default_rng(27052025)
    rows, checks = [], []
    for sample, frame in [("full", x), ("matched", x[x.season >= 2023])]:
        refs = ["specific", "global_rate"]
        if sample == "matched":
            refs += ["specific22", "global22"]
        for regime, sub in [*frame.groupby("regime"), ("all", frame)]:
            groups = list(sub.groupby("season")) if sample == "full" else []
            for year, g in groups + [("pooled", sub)]:
                info = dict(sample=sample, regime=regime, season=year, games=len(g),
                            dates=g.game_date.nunique(), start=g.game_date.min(), end=g.game_date.max())
                v = g.archived-g.center
                variance = (v**2).mean()
                covariance = (v*(g.y-g.observed)).mean()
                within = variance-2*covariance
                model = losses(g, "archived")
                contrasts = {}
                row = dict(**info, over=g.y.mean(), forecast=g.archived.mean(),
                           min_p=g.archived.min(), max_p=g.archived.max(), sd=g.archived.std(ddof=0),
                           variance=variance, covariance=covariance, within=within,
                           brier=model.brier.mean(), logloss=model.logloss.mean())
                for key in ["center"]+refs:
                    baseline = losses(g, key)
                    rate = ((g.center-g.observed)**2-(g[key]-g.observed)**2).mean()
                    diff = model-baseline
                    require(abs(diff.brier.mean()-rate-within) < 1e-12, "Brier identity")
                    row[key+"_rate_term"] = rate
                    row[key+"_brier"] = baseline.brier.mean()
                    row[key+"_logloss"] = baseline.logloss.mean()
                    contrasts[key] = diff.brier
                rows.append(row)
                if year == "pooled":
                    intervals = sensitivity(g, pd.DataFrame(contrasts), rng)
                    for name, diff in contrasts.items():
                        checks.append(dict(**info, reference=name, delta=diff.mean(),
                                           **{k: intervals[name+"_"+k] for k in
                                              ["lo", "hi", "date_min", "date_max",
                                               "season_min", "season_max"]}))
    return pd.DataFrame(rows), pd.DataFrame(checks)
