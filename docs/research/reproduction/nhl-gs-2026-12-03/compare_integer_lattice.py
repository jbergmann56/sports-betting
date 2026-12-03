"""Research-only NHL Grand Salami market-sum proxy; integer-goal lattice.

No actual Grand Salami sportsbook quotes are used. This module must not size
wagers or change frozen V13/V14 Grand Salami production scoring.
"""
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

CLASSES = ("under", "push", "over")
YEARS = (2022, 2023, 2024, 2025)


def load(path):
    rows = []
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"season_end", "date", "phase", "games", "slate_bucket",
                    "actual_goals", "sum_individual_totals", "daily_residual", "mean_market_weight"}
        missing = required - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"Missing columns: {sorted(missing)}")
        seen = set()
        for source in reader:
            if source["phase"] != "regular":
                continue
            row = dict(year=int(source["season_end"]), date=source["date"],
                       games=int(source["games"]), bucket=source["slate_bucket"],
                       goals=float(source["actual_goals"]),
                       line=float(source["sum_individual_totals"]),
                       residual=float(source["daily_residual"]),
                       weight=float(source["mean_market_weight"]))
            if (row["year"], row["date"]) in seen:
                raise ValueError("Duplicate regular-season slate")
            seen.add((row["year"], row["date"]))
            if (row["goals"] != int(row["goals"]) or row["games"] < 1 or
                not 0 < row["weight"] <= 1 or row["line"] <= 0 or
                any(not math.isfinite(row[k]) for k in ("goals", "line", "weight", "residual")) or
                abs(row["goals"] - row["line"] - row["residual"]) > 1e-8):
                raise ValueError(f"Invalid game count, goals, or residual: {row['date']}")
            rows.append(row)
    return rows


def fit(rows):
    if not rows:
        raise ValueError("Empty calibration population")
    w = sum(r["weight"] for r in rows)
    mean = sum(r["weight"] * r["residual"] for r in rows) / w
    var = sum(r["weight"] * (r["residual"] - mean) ** 2 for r in rows) / w
    return mean, max(var, 0.25), w


def normal_cdf(x, mean, sd):
    return 0.5 * math.erfc(-(x - mean) / (sd * math.sqrt(2)))


def lattice_normal(line, residual_mean, residual_var):
    """Discretized normal across legal integer total-goal outcomes."""
    mean = line + residual_mean
    sd = math.sqrt(residual_var)
    i = math.floor(line)
    if line == i:
        under = normal_cdf(i - 0.5, mean, sd)
        through = normal_cdf(i + 0.5, mean, sd)
        return (under, through - under, 1 - through)
    if line == i + 0.5:
        under = normal_cdf(i + 0.5, mean, sd)
        return (under, 0.0, 1 - under)
    raise ValueError("Expected integer or half-integer total line")


def poisson(line):
    """Poisson with mean equal to sum of individual market game totals."""
    mu = line
    i = math.floor(line)
    mass = math.exp(-mu)
    cdf_before = mass
    for k in range(1, i):
        mass *= mu/k
        cdf_before += mass
    if i == 0:
        cdf_before = 0.0
        mass = math.exp(-mu)
    else:
        mass *= mu/i
    if line == i:
        return (cdf_before, mass, max(0.0, 1-cdf_before-mass))
    if line == i + 0.5:
        return (cdf_before+mass, 0.0, max(0.0, 1-cdf_before-mass))
    raise ValueError("Expected integer or half-integer total line")


def mixture(a, b, alpha):
    return tuple(alpha*x + (1-alpha)*y for x, y in zip(a, b))


def outcome(goals, line):
    return "under" if goals < line else "over" if goals > line else "push"


def predict(history, row):
    mu, var, n = fit(history)
    prev = [r for r in history if r["year"] == row["year"] - 1]
    pmu, pvar, _ = fit(prev)
    b = [r for r in history if r["bucket"] == row["bucket"]]
    if b:
        bmu, bvar, bn = fit(b)
        alpha = bn / (bn + 50.0)
    else:
        bmu, bvar, alpha = mu, var, 0.0
    return {
        "baseline_50_50": (0.5, 0.0, 0.5),
        "sumline_poisson": poisson(row["line"]),
        "pooled_lattice": lattice_normal(row["line"], mu, var),
        "previous_year_lattice": lattice_normal(row["line"], pmu, pvar),
        "bucket_lattice": mixture(lattice_normal(row["line"], bmu, bvar),
                                  lattice_normal(row["line"], mu, var), alpha)
    }


def score(rows):
    result = []
    for year in YEARS:
        train = [r for r in rows if r["year"] < year]
        test = [r for r in rows if r["year"] == year]
        if not train or not test or any(r["year"] >= year for r in train):
            raise ValueError("Chronological train/test requirement failed")
        scores = defaultdict(list)
        for row in test:
            y = outcome(row["goals"], row["line"])
            for model, probs in predict(train, row).items():
                if (any((not math.isfinite(p)) or p < -1e-12 for p in probs)
                        or abs(sum(probs) - 1) > 1e-8
                        or (row["line"] % 1 == .5 and probs[1] != 0)):
                    raise ValueError("Invalid probabilities or half-line push")
                p = dict(zip(CLASSES, probs))
                brier = sum((p[k] - (k == y))**2 for k in CLASSES)
                ll = -math.log(max(1e-12, p[y]))
                conditional = None
                if y != "push":
                    po = p["over"] / (p["over"] + p["under"])
                    conditional = (po - (y == "over"))**2
                scores[model].append((brier, ll, conditional))
        summaries={}
        for model, metrics in scores.items():
            x = [r[2] for r in metrics if r[2] is not None]
            summaries[model] = {
                "multiclass_brier": round(sum(r[0] for r in metrics)/len(metrics), 6),
                "multiclass_logloss": round(sum(r[1] for r in metrics)/len(metrics), 6),
                "nonpush_brier": round(sum(x)/len(x), 6),
            }
        result.append({"season_end":year,"slates":len(test),
                       "nonpush":sum(outcome(r["goals"],r["line"])!="push" for r in test),
                       "halfline_slates":sum(r["line"]%1==0.5 for r in test),
                       "model_scores":summaries})
    return result



def audit_v14_bucket_stats(rows, path):
    """Recalculate archived V14 regular-season histogram parameters."""
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        expected = list(csv.DictReader(stream))
    if not expected or len(expected) != len({r["bucket"] for r in rows}):
        raise ValueError("Archived V14 bucket coverage differs from daily data")
    fields = ("effective_days", "weighted_mean_residual", "weighted_sd_residual",
              "p_over_sumline", "p_under_sumline", "p_push_sumline")
    errors = []
    for reference in expected:
        group = [r for r in rows if r["bucket"] == reference["slate_bucket"]]
        if len(group) != int(reference["days"]):
            raise ValueError("Archived V14 bucket day count mismatch")
        mean, variance, n = fit(group)
        over = sum(r["weight"] for r in group if r["residual"] > 0)/n
        under = sum(r["weight"] for r in group if r["residual"] < 0)/n
        push = sum(r["weight"] for r in group if r["residual"] == 0)/n
        actual = (n, mean, math.sqrt(variance), over, under, push)
        errors.extend(abs(x-float(reference[key])) for x, key in zip(actual, fields))
    max_error=max(errors)
    return {"buckets":len(expected),"max_abs_error":max_error,
            "match":max_error < 1e-10}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True,type=Path)
    ap.add_argument("--bucket-stats",type=Path)
    args=ap.parse_args()
    rows=load(args.input)
    report={"study":"NHL_GS_COHERENT_INTEGER_LATTICE_RESEARCH_V1",
            "input_sha256":hashlib.sha256(args.input.read_bytes()).hexdigest(),
            "caveat":"Market-sum proxy only, no actual GS quotes/EV/ROI/Kelly",
            "seasons":score(rows)}
    if args.bucket_stats:
        report["v14_bucket_stats_audit"]=audit_v14_bucket_stats(rows,args.bucket_stats)
    print(json.dumps(report, indent=2))

if __name__=="__main__":
    main()
