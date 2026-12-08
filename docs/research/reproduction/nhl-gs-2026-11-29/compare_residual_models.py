"""NHL Grand Salami regular-season market-sum proxy: chronological research only.

Input NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv is private/external (not committed).
The threshold is SUM OF INDIVIDUAL GAME TOTALS, not the actual Grand Salami
quote. No ROI, Kelly or production release is authorized by this experiment.
"""
import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path

REQUIRED = {"season_end", "date", "phase", "games", "slate_bucket",
            "actual_goals", "sum_individual_totals", "daily_residual",
            "mean_market_weight"}
TEST_YEARS = (2022, 2023, 2024, 2025)


def load(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing fields: {sorted(missing)}")
        rows, seen = [], set()
        for raw in reader:
            if raw["phase"] != "regular":
                continue
            r = {"season": int(raw["season_end"]),
                 "date": date.fromisoformat(raw["date"]),
                 "bucket": raw["slate_bucket"], "games": int(raw["games"]),
                 "goals": float(raw["actual_goals"]),
                 "line": float(raw["sum_individual_totals"]),
                 "residual": float(raw["daily_residual"]),
                 "weight": float(raw["mean_market_weight"])}
            key = (r["season"], r["date"])
            if key in seen:
                raise ValueError(f"Duplicate date {key}")
            seen.add(key)
            if (r["games"] < 1 or r["line"] <= 0 or
                not 0 < r["weight"] <= 1.000001 or
                any(not math.isfinite(r[k]) for k in
                    ("goals", "line", "residual", "weight")) or
                abs(r["goals"] - r["line"] - r["residual"]) > 1e-6):
                raise ValueError(f"Invalid source row {key}")
            rows.append(r)
    return sorted(rows, key=lambda r: (r["season"], r["date"]))


def poisson_conditional_over(mean, line):
    """P(X > line | no push), X is an integer-valued Poisson random variable."""
    if mean <= 0 or line < 0:
        raise ValueError("Mean and line must be positive")
    k = math.floor(line)
    mass = math.exp(-mean)
    cdf = mass
    for j in range(1, k + 1):
        mass *= mean / j
        cdf += mass
    under = cdf - mass if float(line).is_integer() else cdf
    over = max(0.0, 1.0 - cdf)
    return over / (under + over)


def empirical(history, bucket=None, decay_year=None):
    wins = losses = n = 0.0
    for r in history:
        if bucket is not None and r["bucket"] != bucket:
            continue
        w = r["weight"]
        if decay_year is not None:
            w *= 0.5 ** ((date(decay_year, 1, 1) - r["date"]).days / 365.25)
        n += w
        if r["residual"] > 0:
            wins += w
        elif r["residual"] < 0:
            losses += w
    return (wins / (wins + losses) if wins + losses else 0.5, n)


def evaluate_season(history, test, year):
    if not history or any(r["season"] >= year for r in history):
        raise ValueError("Training includes current/future season")
    if any(r["season"] != year for r in test):
        raise ValueError("Test cohort season mismatch")
    pooled, _ = empirical(history)
    prev, _ = empirical([r for r in history if r["season"] == year - 1])
    decay, _ = empirical(history, decay_year=year)
    scores = defaultdict(list)
    over = total = 0
    for r in test:
        if r["residual"] == 0:
            continue
        y = int(r["residual"] > 0)
        over += y
        total += 1
        b, n = empirical(history, bucket=r["bucket"])
        a = n / (n + 50.0)
        p = {
            "coinflip": 0.5,
            "sumline_poisson": poisson_conditional_over(r["line"], r["line"]),
            "pooled_empirical": pooled,
            "bucket_shrunk": a * b + (1-a) * pooled,
            "previous_season": prev,
            "time_decay_365d": decay
        }
        for model, pred in p.items():
            scores[model].append((y, pred))
    models = {}
    for model, preds in sorted(scores.items()):
        brier = sum((y-p)**2 for y,p in preds) / len(preds)
        ll = -sum(y * math.log(min(1-1e-12, max(1e-12, p))) +
                  (1-y) * math.log(min(1-1e-12, max(1e-12, 1-p)))
                  for y,p in preds) / len(preds)
        models[model] = {"brier": round(brier, 6), "logloss": round(ll, 6)}
    return {"season_end": year, "slates": len(test), "nonpush": total,
            "over": over, "over_rate": round(over / total, 6),
            "models": models}


def evaluate(rows):
    seasons = []
    for year in TEST_YEARS:
        past = [r for r in rows if r["season"] < year]
        test = [r for r in rows if r["season"] == year]
        if not test:
            raise ValueError(f"Missing year {year}")
        seasons.append(evaluate_season(past, test, year))
    return {"study": "GS_REGULAR_SUM_OF_GAME_TOTALS_PROXY_V1",
            "warning": "Not actual GS lines/prices; no ROI, Kelly or production decision",
            "seasons": seasons}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    args = ap.parse_args()
    print(json.dumps(evaluate(load(args.input)), indent=2))


if __name__ == "__main__":
    main()
