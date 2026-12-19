"""A11 frozen V4 Total ranking sensitivity within game dates."""
import numpy as np
import pandas as pd
from scripts.research.ncaabb.hgb_rank import placements
from scripts.research.ncaabb.hgb_regime import forecasts, require


def same_date(package):
    x = forecasts(package)
    x["raw"] = x.raw_HistGradientBoosting
    require(x.groupby("game_date").regime.nunique().eq(1).all(), "mixed date regimes")
    cells = []
    for (season, regime, date), g in x.groupby(["season", "regime", "game_date"]):
        y = g.y.to_numpy()
        n = len(y)
        pairs = int(y.sum()*(n-y.sum()))
        cell = dict(season=season, regime=regime, date=date, n=n, pairs=pairs, overs=int(y.sum()))
        for k in ("raw", "archived"):
            if pairs:
                p = g[k].to_numpy()
                auc, _ = placements(y, p)
                diffs = p[y == 1, None] - p[y == 0]
                direct = ((diffs > 0).sum()+0.5*(diffs == 0).sum())/pairs
                require(abs(auc-direct) < 1e-12, "pair enumeration")
                cell[k] = auc
            else:
                cell[k] = np.nan
        cells.append(cell)
    frame = pd.DataFrame(cells)
    rng = np.random.default_rng(27052025)
    output = []
    for year, scope in [*frame.groupby("season"), ("pooled", frame)]:
        for regime, all_cells in [*scope.groupby("regime"), ("all", scope)]:
            keep = all_cells[all_cells.pairs > 0].copy()
            keep["delta"] = keep.archived-keep.raw
            keys = ["raw", "archived", "delta"]
            weighted = keep[keys].mul(keep.n, axis=0).assign(n=keep.n)
            days = weighted.groupby(keep.date).sum().to_numpy()
            dates = len(days)
            row = dict(season=year, regime=regime, eligible=all_cells.n.sum(),
                       total_dates=all_cells.date.nunique(), games=keep.n.sum(), dates=dates,
                       overs=keep.overs.sum(), pairs=keep.pairs.sum(),
                       excluded_cells=len(all_cells)-len(keep))
            draws = []
            for _ in range(100):
                draw = days[rng.integers(0, dates, size=(100, dates))].sum(axis=1)
                draws.append(draw[:, :3]/draw[:, 3:])
            lo, hi = np.quantile(np.vstack(draws), [.025, .975], axis=0)
            for j, key in enumerate(keys):
                row[key] = np.average(keep[key], weights=keep.n)
                row[key+"_lo"], row[key+"_hi"] = lo[j], hi[j]
                row[key+"_equal_date"] = (days[:, j]/days[:, 3]).mean()
                row[key+"_pairs"] = np.average(keep[key], weights=keep.pairs)
                if year == "pooled":
                    omit = [np.average(z[key], weights=z.n) for s in keep.season.unique()
                            for z in [keep[keep.season != s]]]
                    row[key+"_omit_min"], row[key+"_omit_max"] = min(omit), max(omit)
            supported = x[x.game_date.isin(keep.date)]
            require(len(supported) == row["games"], "matched coverage")
            for key in ("raw", "archived"):
                row[key+"_matched_cross_date"] = sum(
                    len(g)*placements(g.y.to_numpy(), g[key].to_numpy())[0]
                    for _, g in supported.groupby(["season", "regime"])
                )/len(supported)
            output.append(row)
    return pd.DataFrame(output)
