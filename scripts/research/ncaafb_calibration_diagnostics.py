"""Research-only diagnostic fits to a checksum-pinned archived cohort.

Never writes source forecasts, invokes an operational scorer, or produces stakes.
Likelihood intervals assume independent Bernoulli outcomes and are nominal only.
"""
import argparse
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit
from scipy.stats import chi2

MEMBER = "slope_calibration_oct23/outer_predictions.csv"
MEMBER_SHA256 = "974a7794f48253e9d24e50614b799ad69a4340a23e6f11f722743b72a3e5ab32"
MODELS = ("Pooled", "Partial pooling", "Continuous")
LR_DROP = float(chi2.ppf(0.95, 1) / 2)


def validate(p, y):
    p, y = np.asarray(p, float), np.asarray(y, float)
    if p.ndim != 1 or y.shape != p.shape or not len(p):
        raise ValueError("INVALID_ARRAY_SHAPE")
    if not np.isfinite(p).all() or not ((p > 0) & (p < 1)).all():
        raise ValueError("INVALID_PROBABILITY")
    if not np.isin(y, [0, 1]).all():
        raise ValueError("INVALID_BINARY_OUTCOME")
    if y.sum() in (0, len(y)):
        raise ValueError("ONE_OUTCOME_CLASS")
    return np.log(p / (1 - p)), y


def offset_intercept(offset, y):
    return float(brentq(lambda a: np.sum(expit(a + offset)) - y.sum(),
                        -float(np.max(offset)) - 40,
                        -float(np.min(offset)) + 40, xtol=1e-12))


def nll(eta, y):
    return float(np.sum(np.logaddexp(0, eta) - y * eta))


def likelihood_interval(profile, optimum):
    target = profile(optimum) + LR_DROP
    def boundary(direction):
        step = 1.0
        for _ in range(60):
            edge = optimum + direction * step
            if profile(edge) >= target:
                return float(brentq(lambda t: profile(t) - target,
                                    min(edge, optimum), max(edge, optimum), xtol=1e-10))
            step *= 2
        raise ValueError("PROFILE_BOUNDARY_NOT_BRACKETED")
    return [boundary(-1), boundary(1)]


def diagnostics(p, y, intervals=True):
    x, y = validate(p, y)
    a = offset_intercept(x, y)
    result = {"n": len(y), "wins": int(y.sum()),
              "cil_alpha": a, "cil_score_residual": float(np.sum(y - expit(a + x)))}
    if intervals:
        result["cil_nominal95_lr_interval"] = likelihood_interval(lambda t: nll(t + x, y), a)
    scale = float(np.std(x))
    if scale < 1e-12:
        result["free_slope_status"] = "NOT_IDENTIFIABLE_CONSTANT_PREDICTOR"
        return result
    if min(x[y == 1]) >= max(x[y == 0]) or min(x[y == 0]) >= max(x[y == 1]):
        result["free_slope_status"] = "NO_FINITE_MLE_SEPARATION"
        return result
    center = float(np.mean(x))
    z = (x - center) / scale
    def score(b):
        aa = offset_intercept(b * z, y)
        return float(np.dot(z, expit(aa + b * z) - y))
    bound = 1.0
    while score(-bound) * score(bound) > 0:
        bound *= 2
        if bound > 2 ** 30:
            raise ValueError("SLOPE_NOT_BRACKETED")
    b = float(brentq(score, -bound, bound, xtol=1e-12))
    ac = offset_intercept(b * z, y)
    beta = b / scale
    result.update(free_slope_status="FINITE_MLE", free_beta=beta,
                  free_alpha=ac - beta * center, free_centered_intercept=ac,
                  logit_center=center, logit_scale=scale,
                  free_score_residual=score(b))
    if intervals:
        def profile(bb):
            aa = offset_intercept(bb * z, y)
            return nll(aa + bb * z, y)
        result["free_beta_nominal95_profile_interval"] = [v / scale for v in likelihood_interval(profile, b)]
    return result


def load_rows(archive):
    with zipfile.ZipFile(archive) as source:
        raw = source.read(MEMBER)
    if hashlib.sha256(raw).hexdigest() != MEMBER_SHA256:
        raise ValueError("SOURCE_HASH_MISMATCH")
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    if len(rows) != 78:
        raise ValueError("COHORT_ROW_COUNT")
    keys = [(r["GameID"], r["Model"]) for r in rows]
    if len(set(keys)) != len(keys) or {r["Model"] for r in rows} != set(MODELS):
        raise ValueError("DUPLICATE_OR_UNKNOWN_MODEL")
    baseline = None
    for model in MODELS:
        subset = sorted([r for r in rows if r["Model"] == model], key=lambda r: r["GameID"])
        identity = [(r["GameID"], r["Year"], r["Week"], r["y"], r["MarketP"]) for r in subset]
        if len(subset) != 26 or (baseline is not None and identity != baseline):
            raise ValueError("COHORT_IDENTITY_CONFLICT")
        baseline = identity
    return rows


def analyze(archive):
    rows = load_rows(archive)
    results = []
    for model in (*MODELS, "No-vig market"):
        source_model = "Pooled" if model == "No-vig market" else model
        subset = sorted([r for r in rows if r["Model"] == source_model], key=lambda r: r["GameID"])
        field = "MarketP" if model == "No-vig market" else "ForecastP"
        p = np.array([float(r[field]) for r in subset])
        y = np.array([int(r["y"]) for r in subset])
        full = diagnostics(p, y)
        week_keys = [(r["Year"], r["Week"]) for r in subset]
        weeks = sorted(set(week_keys), key=lambda k: tuple(map(int, k)))
        leave_week = []
        for key in weeks:
            keep = np.array([k != key for k in week_keys])
            leave_week.append({"omitted_year_week": list(key), **diagnostics(p[keep], y[keep], False)})
        leave_season = []
        for year in sorted({r["Year"] for r in subset}):
            keep = np.array([r["Year"] != year for r in subset])
            leave_season.append({"omitted_season": year, **diagnostics(p[keep], y[keep], False)})
        results.append({"model": model, "full": full,
                        "leave_one_week_out": leave_week,
                        "leave_one_season_out": leave_season})
    return {"source_member": MEMBER, "source_sha256": MEMBER_SHA256,
            "physical_games": 26, "season_week_clusters": 10,
            "method": "offset-intercept and centered-logit free-slope diagnostic MLE; nominal95 likelihood-ratio intervals",
            "interval_limit": "Independent Bernoulli Wilks approximation, not guaranteed small-sample or cluster coverage",
            "sensitivity_limit": "Leave-one-week/season-out ranges are sensitivity analyses, not confidence intervals",
            "forecast_recalibration_authorized": False, "new_prospective_games": 0,
            "results": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.archive), indent=2, sort_keys=True, allow_nan=False))
