"""NCAAFB Phase 7 research. All fits strictly precede their target season."""
from collections import defaultdict
import hashlib
import json
from datetime import timedelta

import numpy as np
from scipy.optimize import minimize

from .ncaafb_p6 import Model, inputs, ratings, read, sample, sha, stamp
from .ncaafb_p6_check import GRIDS

VERSION = "NCAAFB_P7_JOINT_TILT_20261219_V1"
P6_RECEIPT = "03804f0ae0dc08335a9c24dd9e028ee104aa3f4acd2aebee0ab81f480890f257"
PARENT = "fd46d8063df7f9e805683a952fd54e39d84b74966811f18138ee1a744bab7491"


def sources(p6, run):
    if sha(p6 / "receipt.json") != P6_RECEIPT or sha(run / "run_receipt.json") != PARENT:
        raise ValueError("Wrong frozen run")
    for path, name, field in ((p6, "receipt.json", "outputs"), (run, "run_receipt.json", "files")):
        for f, digest in json.loads((path / name).read_bytes())[field].items():
            if sha(path / f) != digest:
                raise ValueError(f"Changed input {f}")
    return Model((p6 / "model.json").read_bytes())


def season_2026(run):
    sched = [r for r in read(run / "model_input.csv") if r["completed"] == "True"]
    for week in range(8, 16):
        target = [r for r in sched if int(r["week"]) == week]
        cutoff = min(stamp(r["start_date"]) for r in target)
        prior = [r for r in sched if int(r["week"]) < week and
                 stamp(r["start_date"]) + timedelta(days=1) <= cutoff]
        table = ratings(prior, cutoff)
        for r in target:
            if r["neutral_site"] not in ("True", "False"):
                raise ValueError("Unknown venue")
            s, t = inputs(table, r["a"], r["h"], r["neutral_site"] == "True")
            a, h = int(float(r["away_points"])), int(float(r["home_points"]))
            yield 2026, week, r["game_id"], s, t, a - h, a + h


def features(margin, total):
    m, t = margin / 20, (total - 55) / 20
    return np.stack([m, t, t, m*m, t*t], axis=-1)


def multiplier(strength, points):
    return np.array([strength / 15, (points - 55) / 10, 1., 1., 1.])


def fit(model, rows, season):
    if not rows or any(not 2023 <= r[0] < season for r in rows):
        raise ValueError("Invalid calibration chronology")
    if len({r[2] for r in rows}) != len(rows):
        raise ValueError("Duplicate training event")
    # Optimize the log normalizer minus the observed moment. This projection
    # does not require an exact held-out final score to occur in the support.
    base = np.stack([model.weights(s, t)[0] for _, _, _, s, t, _, _ in rows])
    design = np.stack([multiplier(r[3], r[4]) for r in rows])
    support = features(model.margin, model.total)
    observed = (np.stack([features(r[5], r[6]) for r in rows]) * design).sum(axis=0)

    def objective(beta):
        tilted = np.exp((design * beta) @ support.T)
        tilted *= base
        z = tilted.sum(axis=1)
        value = np.log(z).sum() - beta @ observed + 12.5 * (beta @ beta)
        moments = ((tilted @ support) / z[:, None] * design).sum(axis=0)
        return value, moments - observed + 25 * beta

    result = minimize(objective, np.zeros(5), jac=True, method="L-BFGS-B",
                      bounds=[(-.35, .35)] * 5, options={"ftol": 1e-12})
    if not result.success or not np.isfinite(result.x).all():
        raise ValueError(str(result.message))
    return dict(version=VERSION, target_year=season, train_years=sorted({r[0] for r in rows}),
                games=len(rows), training_sha256=hashlib.sha256(json.dumps(rows).encode()).hexdigest(),
                beta=result.x.round(9).tolist(), production="NO")


def tilted(model, weights, s, t, params):
    if params["version"] != VERSION or max(params["train_years"]) >= params["target_year"]:
        raise ValueError("Wrong calibration")
    b = multiplier(s, t) * params["beta"]
    w = weights * np.exp(features(model.margin, model.total) @ b)
    w /= w.sum()
    ess = 1 / np.square(w.reshape(2, -1).sum(axis=0)).sum()
    if not np.isfinite(ess) or ess < 10:
        raise ValueError("Insufficient calibrated support")
    return w


def losses(probs, actual):
    if not np.allclose(probs.sum(axis=-1), 1) or np.min(probs[actual]) <= 0:
        raise ValueError("Invalid probabilities")
    return (float(np.square(probs - actual).sum(axis=-1).mean() / 2),
            float(-np.log(probs[actual]).mean()))


def walk(model, history, run):
    training = list(sample(history, False))
    params, results = {}, []
    masks = {}
    for market, cuts in GRIDS.items():
        scores = model.total if market == "Total" else model.margin
        masks[market] = np.array([[scores > c, scores == c, scores < c] for c in cuts], float)
    for year in (2024, 2025, 2026):
        params[year] = fit(model, [r for r in training if r[0] < year], year)
        targets = list(season_2026(run)) if year == 2026 else [r for r in training if r[0] == year]
        for _, week, event, s, t, margin, total in targets:
            w, _ = model.weights(s, t)
            u = tilted(model, w, s, t, params[year])
            for market, cuts in GRIDS.items():
                edge = (total if market == "Total" else margin) - np.array(cuts)
                actual = np.stack([edge > 0, edge == 0, edge < 0], axis=-1)
                r = dict(year=year, week=week, event=event, market=market, observed=actual[:, 0].mean(),
                         push_rate=actual[:, 1].mean(), strength=s, points=t, margin=margin, total=total)
                for key, weight in (("raw", w), ("cal", u)):
                    p = masks[market] @ weight
                    r[key], r[key + "_log"] = losses(p, actual)
                    r[key + "_win"], r[key + "_push"] = p[:, 0].mean(), p[:, 1].mean()
                results.append(r)
    return params, results


def compare(rows, keys):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    for label, g in sorted(groups.items()):
        if len({r["event"] for r in g}) != len(g):
            raise ValueError("Multiple observations for a game")
        delta = np.array([r["cal"] - r["raw"] for r in g])
        sims = np.random.default_rng(71219).choice(delta, (4000, len(g))).mean(axis=1)
        fields = ("raw", "cal", "raw_log", "cal_log", "raw_win", "cal_win",
                  "observed", "raw_push", "cal_push", "push_rate")
        yield dict(zip(keys, label), n=len(g), **{k: float(np.mean([r[k] for r in g])) for k in fields},
                   change=float(delta.mean()), low=float(np.quantile(sims, .025)),
                   high=float(np.quantile(sims, .975)))
