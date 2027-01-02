"""A11 descriptive discrimination within historical season and regime."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from scripts.research.ncaabb.hgb_regime import forecasts, require


def placements(y, score):
    """AUC and per-game contributions to its linearized sampling error."""
    positive = y == 1
    a, b = score[positive], score[~positive]
    require(len(a) and len(b) and np.isfinite(score).all(), "AUC support")

    def midrank(reference, value):
        ref = np.sort(reference)
        return (np.searchsorted(ref, value, "left") +
                np.searchsorted(ref, value, "right")) / (2*len(ref))

    win, loss = midrank(b, a), 1-midrank(a, b)
    auc = win.mean()
    require(abs(auc-loss.mean()) < 1e-12 and abs(auc-roc_auc_score(y, score)) < 1e-12,
            "AUC crosscheck")
    influence = np.empty(len(y))
    influence[positive] = (win-auc)/len(a)
    influence[~positive] = (loss-auc)/len(b)
    return auc, influence


def analyze(package):
    d = forecasts(package)
    d["raw"] = d.raw_HistGradientBoosting
    cells = []
    for (season, regime), g in d.groupby(["season", "regime"]):
        z = g[["season", "regime", "game_date", "y"]].copy()
        for name in ("raw", "archived"):
            auc, influence = placements(g.y.to_numpy(), g[name].to_numpy())
            z[name] = auc
            z[name+"_if"] = influence*len(g)
        z["delta"] = z.archived-z.raw
        z["delta_if"] = z.archived_if-z.raw_if
        ranks = g[["raw", "archived"]].rank()
        z["order"] = ("same" if ranks.raw.eq(ranks.archived).all() else
                      "reversed" if (ranks.raw+ranks.archived).eq(len(g)+1).all() else "mixed")
        cells.append(z)
    frame = pd.concat(cells)
    rows = []
    for season, block in [*frame.groupby("season"), ("pooled", frame)]:
        for regime, g in [*block.groupby("regime"), ("all", block)]:
            row = dict(season=season, regime=regime, games=len(g), overs=int(g.y.sum()),
                       dates=g.game_date.nunique(), order="/".join(sorted(g.order.unique())))
            for key in ("raw", "archived", "delta"):
                point = g[key].mean()
                daily = g.groupby("game_date")[key+"_if"].sum()/len(g)
                se = np.sqrt(daily.pow(2).sum()*len(daily)/(len(daily)-1))
                row[key] = point
                row[key+"_lo"] = point-1.96*se
                row[key+"_hi"] = point+1.96*se
                if season == "pooled":
                    omit = [g.loc[g.season.ne(y), key].mean() for y in g.season.unique()]
                    row[key+"_omit_min"], row[key+"_omit_max"] = min(omit), max(omit)
            rows.append(row)
    return pd.DataFrame(rows)
