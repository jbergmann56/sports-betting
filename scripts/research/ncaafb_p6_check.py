"""Season holdout diagnostics. Grid thresholds are tests, never bookmaker lines."""
from collections import defaultdict
from itertools import product

import numpy as np

from .ncaafb_p6 import sample

GRIDS = {"Moneyline": [0], "Spread": [-14, -7, -3, 3, 7, 14], "Total": [40, 45, 50, 55, 60, 65]}


def evaluate(model, history):
    # Each game contributes once per market. All thresholds in a game stay together.
    base = np.full(len(model.margin), 1 / len(model.margin))
    by_market = {}
    for market, thresholds in GRIDS.items():
        values = model.total if market == "Total" else model.margin
        masks = np.array([[values > t, values == t, values < t] for t in thresholds], float)
        by_market[market] = masks, masks @ base
    for year, week, event, s, p, margin, total in sample(history, False):
        w, ess = model.weights(s, p)
        for market, thresholds in GRIDS.items():
            masks, baseline = by_market[market]
            pred = masks @ w
            outcome = (total if market == "Total" else margin) - np.array(thresholds)
            y = np.stack([outcome > 0, outcome == 0, outcome < 0], axis=1)
            if not np.allclose(pred.sum(axis=1), 1) or np.min(pred[y]) <= 0:
                raise ValueError("Invalid outcome mass")
            result = dict(year=year, week=week, event=event, market=market, ess=ess,
                          p_win=pred[:, 0].mean(), observed=y[:, 0].mean(),
                          p_push=pred[:, 1].mean(), pushed=y[:, 1].mean())
            for label, probs in (("base", baseline), ("model", pred)):
                # Half multiclass Brier equals binary Brier for a two-way market.
                result[label] = float(np.square(probs - y).sum(axis=1).mean() / 2)
                result[label + "_log"] = float(-np.log(probs[y]).mean())
            yield result


def summary(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[("bowls" if row["week"] == 16 else "regular") + "_" + row["market"]].append(row)
    for key, group in groups.items():
        fields = ("base", "model", "base_log", "model_log", "p_win", "observed", "p_push", "pushed")
        loss = np.array([x["model"] - x["base"] for x in group])
        blocks = [loss[[r["year"] == yr for r in group]] for yr in (2023, 2024, 2025)]
        deltas = [np.concatenate(b).mean() for b in product(blocks, repeat=3)]
        yield key, dict(n=len(group), **{k: float(np.mean([x[k] for x in group])) for k in fields},
                        deltas_by_year=[float(x.mean()) for x in blocks],
                        season_resample_range=[float(min(deltas)), float(max(deltas))])
