"""MOD-01. Private frozen-source diagnostics, no quotes, fitting or operational writes."""
import collections
import csv
import datetime
import hashlib
import io
import json
import math
import statistics
import zipfile
from itertools import groupby

import numpy as np


CONFIG = "df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771"
R3 = "4c1463c7a38b93c40af031bfa4ae6f1b8221b3c5b4adba8f32d5e6280b50dbb2"
R4 = "41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6"
RECOVERY = "8db0597a7d5dc7c670d2a5317bf31f4dd0e64aefb4791d292011384938d180ee"
SEASONS = ("2024/2025", "2025/2026")
DATE = datetime.date.fromisoformat


def check(ok):
    if not ok:
        raise ValueError("Evidence check failed")


def pinned(data, digest):
    check(hashlib.sha256(data).hexdigest() == digest)
    return data


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def trace(manifest, chronology, replay):
    m = json.loads(pinned(manifest.read_bytes(),
        "32271aaddc6378c017c56ac04de76e8fa4d6829b870c839df00f8041f9835acc"))
    history = rows(pinned(chronology.read_bytes(), m["chronology_sha256"]))
    ledger = rows(pinned(replay.read_bytes(), m["prior_replay_sha256"]))
    check(len(history) == len({g["game_key"] for g in history}) == m["historical_games"])
    check(max(g["date"] for g in history) == m["cutoff"] < m["date"])
    check(len({(g["game"], g["method"], g["market"]) for g in ledger}) == len(ledger))
    return history, dict(n=len(history), first=min(g["date"] for g in history),
                         last=m["cutoff"], games=len({g["game"] for g in ledger}),
                         methods=dict(collections.Counter(g["method"] for g in ledger)))


def load_release(path, digest, history):
    check(digest in (R3, R4))
    with zipfile.ZipFile(io.BytesIO(pinned(path.read_bytes(), digest))) as z:
        root = "nba_authoritative_r3/" if digest == R3 else "nba_previous_production_r4/production/"
        core = z.read(root + "scoring_core.py").decode()
        wrapper = z.read(root + "nba.py").decode()
        config = json.loads(pinned(z.read(root + "data/v27_coefficients.json"), CONFIG))
        games = rows(z.read(root + "data/history.csv"))
    check("max(dates)>=cutoff" in wrapper and ".days>7" in wrapper)
    games.sort(key=lambda g: (g["date"], g["game_key"]))
    check(len({g["game_key"] for g in games}) == len(games))
    def identity(g):
        return tuple(g[k] for k in ("game_key", "date", "season", "away", "home"))
    check({identity(g) for g in games if g["date"] < "2026-10-24"} == {identity(g) for g in history})
    return core, config, games


def blocks(core):
    # Only audited, hash-pinned definitions and history loop from load_release.
    # Exclude imports, quote handling, file writes and policy logic.
    init = core[core.index("def newteam"):core.index("bydate=")]
    build = core[core.index("bydate="):core.index("for daystr,")]
    update = core[core.index("for daystr,"):core.index("def predict")]
    predict = core[core.index("def predict"):core.index("def implied")]
    return tuple(compile(s, "<pinned structural excerpt>", "exec")
                 for s in (init + predict, build, update))


def state(init, config):
    env = dict(C=config, collections=collections, datetime=datetime,
               math=math, statistics=statistics)
    exec(init, env)
    return env


def forecast(env, g):
    features = env["makefeature"](g["home"], g["away"], DATE(g["date"]))
    return tuple(env["predict"](name + "_structural", features)
                 for name in ("moneyline", "spread", "total"))


def scoring_check(release, reverse=False):
    core, config, games = release
    init, build, update = blocks(core)
    env = state(init, config)
    prior = []
    output = {}
    excluded = collections.Counter()
    audits = 0
    for date, group in groupby(games, key=lambda g: g["date"]):
        day = list(group)
        if day[0]["season"] > SEASONS[-1]:
            break
        if day[0]["season"] in SEASONS:
            gap = (DATE(date) - DATE(prior[-1]["date"])).days
            check(gap > 0)
            if gap > 7:
                excluded[date] += len(day)
            else:
                check(env["season"] == day[0]["season"])
                for g in (reversed(day) if reverse else day):
                    check(g["home"] in env["teams"] and g["away"] in env["teams"])
                    output[g["game_key"]] = forecast(env, g)
                # Rebuild an entire strict history prefix on two independent dates.
                if not reverse and date in ("2024-12-25", "2025-12-25"):
                    ref = state(init, config)
                    ref["hist"] = prior
                    exec(build, ref)
                    exec(update, ref)
                    for g in day:
                        check(forecast(ref, g) == output[g["game_key"]])
                        audits += 1
        # Consume outcomes only after all forecasts for this date are frozen.
        env["bydate"] = {date: day[::-1] if reverse else day}
        exec(update, env)
        prior.extend(day)
    return output, dict(excluded), audits


def sensitivity(recovery, config):
    with zipfile.ZipFile(io.BytesIO(pinned(recovery.read_bytes(), RECOVERY))) as z:
        data = rows(z.read("NBA_V27_FORENSIC_RECOVERY/recovered_predictions.csv"))
    games = [g for g in data if g["Season"] == SEASONS[0]]
    check(len(games) == len({g["Game_Key"] for g in games}) == 1321)
    check([g["Date"] for g in games] == sorted(g["Date"] for g in games))
    model = config["models"]["total_structural"]
    def predict(g, avg):
        result = model["intercept"]
        for f in model["features"]:
            x = avg if f["Feature"] == "league_avg_total" else float(g[f["Feature"]])
            result += f["Coefficient_Standardized"] * (x - f["Scaler_Mean"]) / f["Scaler_Scale"]
        return result
    cumulative = n = exposed = 0
    results = []
    for _, group in groupby(games, key=lambda g: g["Date"]):
        prior_day = cumulative / n if n else 220.
        for i, g in enumerate(group):
            sequential = cumulative / n if n else 220.
            check(abs(sequential - float(g["league_avg_total"])) < 1e-10)
            base = predict(g, sequential)
            check(abs(base - float(g["total_structural"])) < 1e-10)
            fixed = predict(g, prior_day)
            if i == 0:
                check(base == fixed)
            results.append((base, fixed, float(g["total_actual"])))
            cumulative += float(g["total_actual"])
            exposed += int(i > 0)
            n += 1
    base, fixed, y = np.array(results).T
    shift = np.abs(fixed-base)
    return dict(n=n, exposed=exposed, changed=int((shift > 1e-10).sum()),
                mean_abs=float(shift.mean()), p95=float(np.quantile(shift, .95)),
                max_abs=float(shift.max()), over_one=int((shift > 1).sum()),
                mae=[float(np.abs(x-y).mean()) for x in (base, fixed)],
                rmse=[float(np.sqrt(np.mean((x-y)**2))) for x in (base, fixed)])


def metrics(group, predictions):
    by_week = collections.defaultdict(list)
    for g in group:
        h, a = float(g["home_score"]), float(g["away_score"])
        day = DATE(g["date"])
        pair = []
        for forecast_map in predictions:
            p, margin, total = forecast_map[g["game_key"]]
            check(h != a and 0 < p < 1)
            dm, dt = margin - (h-a), total - (h+a)
            pair.append([(p - int(h > a))**2, -math.log(p if h > a else 1-p),
                         abs(dm), abs(dt), dm**2, dt**2])
        by_week[day - datetime.timedelta(days=day.weekday())].append(pair)
    sizes = np.array([len(v) for v in by_week.values()])
    sums = np.array([np.sum(v, axis=0) for v in by_week.values()])
    def summarize(values):
        values[..., 4:] = np.sqrt(values[..., 4:])
        return values
    overall = summarize(sums.sum(axis=0) / sizes.sum())
    w = len(sizes)
    draws = np.random.default_rng(2911).integers(0, w, (3000, w))
    samples = summarize(sums[draws].sum(axis=1) / sizes[draws].sum(axis=1)[:, None, None])
    intervals = np.quantile(samples[:, 0] - samples[:, 1], [.025, .975], axis=0)
    names = ("brier", "log_loss", "margin_mae", "total_mae", "margin_rmse", "total_rmse")
    return dict(n=len(group), first=group[0]["date"], last=group[-1]["date"], weeks=w,
                columns=["R3", "R4", "R3_minus_R4", "low95", "high95"],
                estimates={k: [float(x), float(y), float(x-y), *intervals[:, i].tolist()]
                           for i, (k, (x, y)) in enumerate(zip(names, overall.T, strict=True))})


def analyze(manifest, chronology, replay, recovery, r3, r4):
    history, audit = trace(manifest, chronology, replay)
    releases = [load_release(r3, R3, history), load_release(r4, R4, history)]
    result = dict(trace=audit, sensitivity=sensitivity(recovery, releases[0][1]),
                  prefix_checks=[], order_checks=[])
    runs = []
    for release in releases:
        output, skipped, n = scoring_check(release)
        reversed_output, excluded, _ = scoring_check(release, reverse=True)
        check(n == 10 and skipped == excluded and output == reversed_output)
        runs.append((output, skipped))
        result["prefix_checks"].append(n)
        result["order_checks"].append(len(output))
    check(runs[0][1] == runs[1][1] and runs[0][0].keys() == runs[1][0].keys())
    result["stale"] = runs[0][1]
    for season in SEASONS:
        left, right = [{g["game_key"]: g for g in rel[2] if g["season"] == season}
                       for rel in releases]
        check(left.keys() == right.keys())
        usable = []
        conflicts = 0
        for key, g in left.items():
            check(all(g[k] == right[key][k] for k in ("date", "home", "away")))
            if key not in runs[0][0]:
                check(g["date"] in result["stale"])
                continue
            if any(float(g[k]) != float(right[key][k]) for k in ("home_score", "away_score")):
                conflicts += 1
                continue
            usable.append(g)
        result[season] = metrics(usable, [run[0] for run in runs])
        result[season].update(source_games=len(left), conflicts=conflicts)
    return result
