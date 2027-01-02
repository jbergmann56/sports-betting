"""Read-only A3 replay of the October 28 historical individual game totals.

Call evaluate with both original ZIP paths, day0_overlap_observations.csv
and anchor_market_pairs.csv in that order.
No archive code is run. Return aggregate research statistics only.
"""

import csv
import hashlib
import io
import json
import math
import statistics
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from zipfile import ZipFile

PHASE = "87363677b59c57355d2763c5fda5cb7c156840374ec3ffbc1d8aba4da0687a42"
FORWARD = "5fcfd939ea528a281ab315c03023e6e3db786bf35c96120021b95b05f09c8ddf"
LINES = (5.5, 6.0, 6.5)
BASE = "T0_V15_POISSON"
mean = statistics.fmean


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def member(archive, name):
    path, = [p for p in archive.namelist() if p.endswith("/" + name)]
    return archive.read(path)


def read_rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def indexed(rows):
    result = {r["game_id"]: r for r in rows}
    require(len(result) == len(rows), "Duplicate game")
    return result


def feature_vector(r, game, start):
    def difference(field):
        home, away = game["home_" + field], game["away_" + field]
        return float(home) - float(away) if home and away else 0.0

    return {
        "mu_center": float(r["v15_oos_clone_mu"]) - 6,
        "season_trend": int(r["season_end"]) - 2023,
        "early30": float((date.fromisoformat(r["date"]) - start).days <= 30),
        "srs_home_diff": difference("pregame_srs"),
        "rest_home_diff": max(-5, min(5, difference("days_since_game"))),
    }


def predicted_mean(raw, features, fit):
    beta = fit.get("coef", fit.get("coefficients"))
    inputs = [(features[k] - m) / sd for k, (m, sd) in fit["scaling"].items()]
    require(len(beta) == len(inputs) + 1, "Coefficient dimension")
    return raw * math.exp(beta[0] + math.fsum(b * x for b, x in zip(beta[1:], inputs)))


def probabilities(mu, line):
    # Separate the mass at six from the conditional tail at the integer line.
    mass = math.exp(-mu)
    under = 0.0
    for k in range(math.ceil(line)):
        under += mass
        mass *= mu / (k + 1)
    push = mass if line == 6 else 0.0
    over = 1 - under - push
    require(min(under, over) > 0 and push >= 0, "Invalid distribution")
    return push, over / (1 - push)


def loss(p, event):
    return -math.log(p) if event else -math.log1p(-p)


def acquisition_overlap(history, receipt_path, anchor_path):
    """Compare populations only. A shared game cannot establish a shared forecast."""
    receipt_bytes = Path(receipt_path).read_bytes()
    anchor_bytes = Path(anchor_path).read_bytes()
    require(digest(receipt_bytes) ==
            "3822c4e60f4602dd1289abdc615ffc6e4460a67a8f2d6dbd5a5c312613f51a90",
            "Receipt inventory mismatch")
    require(digest(anchor_bytes) ==
            "79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419",
            "Anchor cohort mismatch")
    receipts = read_rows(receipt_bytes)
    anchors = read_rows(anchor_bytes)
    selected = {(x["game_id"], x["market"]): x for x in receipts if x["edition"] == "selected"}
    require(len(selected) == 654, "Selected receipt count")
    for x in anchors:
        original = selected[x["game_id"], x["market"]]
        for key in ("date", "response_sha256", "event_id", "market_id",
                    "capture_utc", "price_id", "other_price_id"):
            require(x[key] == original[key], "Changed contract or snapshot")
        if x["game_id"] in history:
            g = history[x["game_id"]]
            require((x["date"], x["away"], x["home"]) ==
                    (g["date"], g["away"], g["home"]), "Anchor team mismatch")

    results = {}
    for season in sorted({r["season"] for r in receipts}):
        boards = [r for r in selected.values() if r["market"] == "OU" and r["season"] == season]
        shared = {r["game_id"] for r in boards if r["game_id"] in history}
        require(all(history[r["game_id"]]["date"] == r["date"]
                    for r in boards if r["game_id"] in shared), "Receipt date mismatch")
        common = [r for r in anchors if r["game_id"] in shared]
        results[season] = {
            "boards": len(boards), "common_games": len(shared),
            "anchor_games": len({r["game_id"] for r in common}),
            "anchor_over_6_5_games": sum(r["market"] == "OU" for r in common),
        }
    return results


def evaluate(phase2_path, forward_freeze_path, receipt_path, anchor_path):
    phase, forward = Path(phase2_path).read_bytes(), Path(forward_freeze_path).read_bytes()
    require(digest(phase) == PHASE and digest(forward) == FORWARD, "Archive mismatch")
    names = [
        "phase2_research.py", "seasonality_stress.py", "UNIFIED_NHL_GAME_MASTER.csv",
        "HISTORICAL_WALK_FORWARD_RESEARCH.csv", "GAME_LEVEL_RESEARCH_PREDICTIONS_2025.csv",
        "SEASONALITY_2025_RESEARCH.csv", "FITTED_PARAMETERS_RESEARCH.json",
        "SEASONAL_SHADOW_PARAMETERS.json",
    ]
    with ZipFile(io.BytesIO(phase)) as a, ZipFile(io.BytesIO(forward)) as b:
        inputs = {n: member(a, n) for n in names}
        for name in names[-2:]:
            require(inputs[name] == member(b, name), "Forward parameter mismatch")

    master = indexed(read_rows(inputs[names[2]]))
    history = indexed(read_rows(inputs[names[3]]))
    starts = {}
    for gid, r in history.items():
        g = master[gid]
        require((g["home_abbr"], g["away_abbr"], g["date"], g["season_end"]) ==
                (r["home"], r["away"], r["date"], r["season_end"]), "Identity mismatch")
        require(g["feature_forecast_cutoff"] == r["date"], "Feature date mismatch")
        year = int(r["season_end"])
        require(int(r["train_through_season"]) == year - 1, "Season leakage")
        day = date.fromisoformat(r["date"])
        starts[year] = min(day, starts.get(year, day))

    features = {gid: feature_vector(r, master[gid], starts[int(r["season_end"])])
                for gid, r in history.items()}
    train = [gid for gid, r in history.items() if r["season_end"] in ("2023", "2024")]
    test = sorted((gid for gid, r in history.items() if r["season_end"] == "2025"),
                  key=lambda gid: (history[gid]["date"], gid))
    require((len(train), len(test)) == (2621, 1312), "Wrong cohort")
    goals = {gid: int(g["home_goals"]) + int(g["away_goals"]) for gid, g in master.items()}
    raw = {gid: float(r["v15_oos_clone_mu"]) for gid, r in history.items()}
    parameters = json.loads(inputs[names[6]])["totals"]
    scale = next(x["scale"] for x in parameters if "scale" in x)
    require(abs(scale - sum(goals[i] for i in train) / sum(raw[i] for i in train)) < 1e-10,
            "Scale mismatch")
    shifts = {x["line"]: x["intercept"] for x in parameters if "intercept" in x}
    fits = [x for x in parameters if "scaling" in x] + json.loads(inputs[names[7]])["fits"]
    moment_errors = []
    for fit in fits:
        for key, (m, sd) in fit["scaling"].items():
            values = [features[i][key] for i in train]
            moment_errors.extend([abs(mean(values) - m), abs(statistics.pstdev(values) - sd)])
    require(max(moment_errors) < 1e-10, "Training moments mismatch")

    expected = {}
    scores = defaultdict(list)
    for index, gid in enumerate(test):
        means = {BASE: raw[gid], "T1_GLOBAL_MEAN_SCALE": raw[gid] * scale}
        for fit in fits:
            means[fit["model"]] = predicted_mean(raw[gid], features[gid], fit)
        actual = goals[gid]
        day = history[gid]["date"]
        for model, mu in means.items():
            count_loss = mu - actual * math.log(mu) + math.lgamma(actual + 1)
            scores[model, "TOTAL_COUNT"].append((index, day, mu, actual, count_loss))
            for line in LINES:
                push, direction = probabilities(mu, line)
                market = f"TOTAL_OVER_{line}"
                if line == 6:
                    push_loss = loss(push, actual == 6)
                    scores[model, "PUSH_6"].append((index, day, push, actual == 6, push_loss))
                    joint = push_loss + (0 if actual == 6 else loss(direction, actual > 6))
                    scores[model, "JOINT_6"].append((index, day, None, actual, joint))
                if actual == line:
                    continue
                event = int(actual > line)
                scores[model, market].append((index, day, direction, event, loss(direction, event)))
                if model.startswith(("T0", "T1", "T2", "T4")):
                    expected[gid, market, model] = (day, event, direction)
                if model == BASE:
                    shifted = 1 / (1 + (1 / direction - 1) * math.exp(-shifts[line]))
                    expected[gid, market, "T3_THRESHOLD_SHIFT"] = (day, event, shifted)

    errors = []
    for r in read_rows(inputs[names[4]]):
        if not r["market"].startswith("TOTAL_OVER_"):
            continue
        day, event, p = expected.pop((r["game_id"], r["market"], r["model"]))
        require(day == r["date"] and event == int(r["actual"]) and r["season_end"] == "2025",
                "Archived label mismatch")
        errors.append(abs(float(r["model_p"]) - p))
    require(not expected and len(errors) == 18930 and max(errors) < 1e-10, "Prediction mismatch")

    summaries = read_rows(inputs[names[5]])
    summary_errors = []
    for r in summaries:
        subset = [v for v in scores[r["model"], r["market"]] if r["cohort"] == "FULL_2025"
                  or (v[0] < 187) == (r["cohort"] == "FIRST_187")]
        require(len(subset) == int(r["n"]), "Cohort mismatch")
        summary_errors.append(abs(mean(v[4] for v in subset) - float(r["log_loss"])))
        if r["brier"]:
            summary_errors.append(abs(mean((v[2] - v[3])**2 for v in subset) - float(r["brier"])))
    require(len(summaries) == 60 and max(summary_errors) < 1e-10, "Seasonal replay mismatch")

    metrics = {}
    for (model, market), group in scores.items():
        controls = scores[BASE, market]
        require([x[:2] for x in controls] == [x[:2] for x in group], "Missing control")
        differences = [x[4] - y[4] for x, y in zip(group, controls)]
        result = {"n": len(group), "loss": mean(x[4] for x in group),
                  "loss_minus_T0": mean(differences)}
        if market != "JOINT_6":
            result.update(mean_prediction=mean(x[2] for x in group),
                          observed=mean(x[3] for x in group))
            if market != "TOTAL_COUNT":
                result["brier"] = mean((x[2] - x[3])**2 for x in group)
        if market == "JOINT_6":
            by_day = defaultdict(list)
            for x, d in zip(group, differences):
                by_day[x[1]].append(d)
            omit = [(sum(differences) - sum(block)) / (len(group) - len(block))
                    for block in by_day.values()]
            result["omit_date_range"] = [min(omit), max(omit)]
            # Date-cluster sandwich for the paired, game-weighted mean.
            center = mean(differences)
            clusters = len(by_day)
            residuals = [sum(block) - len(block) * center for block in by_day.values()]
            se = math.sqrt(clusters / (clusters - 1) * sum(x*x for x in residuals)) / len(group)
            result["pointwise_95_normal_date_cluster"] = [center - 1.96*se, center + 1.96*se]
        metrics.setdefault(model, {})[market] = result

    return {
        "population_overlap": acquisition_overlap(history, receipt_path, anchor_path),
        "phase2_sha256": PHASE, "forward_sha256": FORWARD,
        "member_hashes": {n: digest(data) for n, data in inputs.items()},
        "training_by_season": dict(Counter(history[i]["season_end"] for i in train)),
        "excluded_master_ids": sorted(set(master) - set(history)),
        "test_dates": len({history[i]["date"] for i in test}),
        "test_range": [history[i]["date"] for i in (test[0], test[-1])],
        "historical_input_labels": dict(Counter(history[i]["total_input_provenance"] for i in test)),
        "training_moment_checks": len(moment_errors), "max_moment_error": max(moment_errors),
        "predictions_verified": len(errors), "max_probability_error": max(errors),
        "seasonal_summary_rows": len(summaries), "max_metric_error": max(summary_errors),
        "pushes_at_six": sum(goals[i] == 6 for i in test), "metrics": metrics,
    }
