"""Recheck the seven existing V3 moneyline contrasts in 2023-24 only."""
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import fmean

from scipy.stats import t

from v3_ml_cell_replay import MANIFEST, PINS, WALK, table

METRICS = "NHL_ML_CHAMPION_CHALLENGER_METRICS.csv"
CLUSTERS = "NHL_ML_CLUSTERED_LOGLOSS_COMPARISONS.csv"


def holm(ps):
    ordered = sorted(ps, key=ps.get)
    floor = 0.
    result = {}
    for i, name in enumerate(ordered):
        floor = max(floor, min(1., (len(ps) - i) * ps[name]))
        result[name] = floor
    return result


def paired(deltas, weeks):
    """Game-weighted mean and one-way cluster sandwich for an intercept."""
    assert len(deltas) == len(weeks)
    mean = fmean(deltas)
    sums = defaultdict(float)
    for d, block in zip(deltas, weeks):
        sums[block] += d - mean
    g = len(sums)
    assert g > 1
    se = math.sqrt(g / (g - 1) * sum(s * s for s in sums.values())) / len(deltas)
    width = t.ppf(.975, g - 1) * se
    return mean, mean - width, mean + width, 2 * t.sf(abs(mean) / se, g - 1)


def check(folder):
    pins = {METRICS: "31abefae9a57d6ca9960badaa028e7e1ab373abbc34bb8f8e1315ea46c6f4d1d",
            CLUSTERS: "35ee97a9d766ccad8314c75e8fe6360505d3ae1f5ebda5e6b38e827c979af9bd",
            WALK: PINS[WALK], MANIFEST: PINS[MANIFEST]}
    for name, pin in pins.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == pin
    models = json.loads((folder / MANIFEST).read_text())["models"]
    assert models[0] == "MarketAnchor" and len(set(models)) == len(models) == 8
    rows = [r for r in table(folder / WALK).values() if r["season_end"] == "2024"]
    assert len(rows) == 1398
    assert all(r["evaluation_status"] == "Forward validation" and r["prediction_fit_through_season"] == "2023"
               for r in rows)
    weeks = [date.fromisoformat(r["date"]).isocalendar()[:2] for r in rows]
    assert len(set(weeks)) == 38
    labels = [int(r["home_win"]) for r in rows]
    assert set(labels) == {0, 1}
    def reference(name):
        with (folder / name).open() as f:
            return {r["model"]: r for r in csv.DictReader(f) if r["season_end"] == "2024"}
    metrics, archived = reference(METRICS), reference(CLUSTERS)
    ps, results = {}, []
    for model in models:
        probs = [float(r[model + "_probability"]) for r in rows]
        assert all(0 < p < 1 for p in probs)
        losses = [-math.log(p if y else 1 - p) for p, y in zip(probs, labels)]
        result = dict(model=model, games=len(labels), weeks=len(set(weeks)), observed=fmean(labels),
                      mean_p=fmean(probs), bias_pp=100 * (fmean(probs) - fmean(labels)),
                      brier=fmean((p-y)**2 for p,y in zip(probs, labels)), log_loss=fmean(losses))
        for field in ("brier", "log_loss"):
            assert abs(result[field] - float(metrics[model][field])) < 1e-8
        if model == models[0]:
            baseline = losses
        else:
            delta, lo, hi, ps[model] = paired([a-b for a,b in zip(losses, baseline)], weeks)
            assert abs(delta - float(archived[model]["point"])) < 1e-8
            result.update(delta=delta, ci_low=lo, ci_high=hi, p=ps[model])
        results.append(result)
    adjusted = holm(ps)
    for row in results:
        if row["model"] in adjusted:
            row["holm_p"] = adjusted[row["model"]]
        yield {k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()}


if __name__ == "__main__":
    rows = list(check(Path(sys.argv[1])))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[1], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
