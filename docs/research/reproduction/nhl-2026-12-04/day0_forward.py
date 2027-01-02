"""Replay only the archived October Day-0 research folds under the predeclared protocol."""
import csv
import io
import json
from collections import defaultdict
from datetime import date, timedelta
from zipfile import ZipFile

import numpy as np
from scipy.special import expit, logit
from scipy.stats import t

import day0_price_lineage as source
from structural_totals_replay import SCHEDULE
from v3_ml_validation_check import holm

HERE = source.HERE
YEARS = (2023, 2024, 2025)
MARKETS = ("ML", "PL", "OU")
PINS = {
    "OBSERVED_PRICE_ALL_CONTROLS.csv": source.CONTROL,
    "ROLLING_TRAINED_SEGMENTS.csv": "686b8193172b6a5a5cb8a69535d01b1ac48900ce8102013aa043567908eba608",
    "CHRONOLOGICAL_DAY0_PREDICTIONS.csv": "3b4500585e5eed85e6468efe72d37d681d323577fd373f5221d8c374f8ec4741",
    "run_day0_expanded.py": "c55c5b56a9f8578d6af68d08de491c25b2009e9202d9f5307f6a56a88a28da3f",
}


def local(path, digest):
    return source.checked(path.read_bytes().replace(b"\r\n", b"\n"), digest)


def records(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def inputs(db, downloads, recovered):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    local(HERE.parents[1] / "decisions/2026-12-29-nhl-day0-forward-protocol.md",
          "b55f55b5d8770c1278e1f11d05cb79f5de8604bb31ee600a0e4c6a938d96d806")
    tables = source.inputs(db, downloads, recovered)
    for name, text in source.audit(*tables).items():
        assert (HERE / name).read_text(encoding="utf8") == text
    origins = records(local(HERE / "workbook_market_origins.csv",
                            "4951eae27e86ffb9b27c46b551d9dfb41cdfec731391c9a4aaeaaefa89e59ceb"))
    formula = {r["game_id"] for r in origins if r["market"] == "pl" and r["origin"].endswith("_from_ml")}
    assert len(formula) == 11
    archive = source.checked((downloads / "NHL_FOUR_MODEL_BENCHMARK_PACKAGE_2026-11-17.zip").read_bytes(),
                             "c3ed7bf45765d96fcec202672df3366e93814d9c41f4f65f915777c204a9f0be")
    with ZipFile(io.BytesIO(archive)) as z:
        inner = source.checked(z.read("NHL_EXTERNAL_BASELINES_2026-11-17/inputs/nhl_models/"
                                      "NHL_DAY0_PRODUCTION_ROLLOUT_OCT27_2026_10_26.zip"),
                               "c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91")
    with ZipFile(io.BytesIO(inner)) as z:
        data = {name: source.checked(z.read("nhl_rebuild/day0_recovered/expanded/" + name), digest)
                for name, digest in PINS.items()}
    with ZipFile(downloads / "NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip") as z:
        schedule = json.loads(source.checked(z.read(SCHEDULE),
                              "79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8"))
    controls, fits, predictions = [records(data[n]) for n in PINS if n.endswith(".csv")]
    assert (len(controls), len(fits), len(predictions)) == (20470, 66, 9236)
    games = {str(g["game_id"]): g for g in schedule if g["game_type"] == "R" and 2021 <= g["season"] <= 2025}
    assert len(games) == 6116
    return controls, fits, predictions, games, tables[-1], formula


def label(market, side, home, away, row):
    assert side in source.sides(market) and home != away
    if market == "OU":
        margin = (home + away - float(row["total_line"])) * (1 if side == "over" else -1)
    else:
        line = float(row["pl_away"]) if market == "PL" else 0
        margin = (away + line - home) * (1 if side == "away" else -1)
    return int(margin > 0), int(margin == 0)


def key(r):
    return r["game_id"], r["market"], r["side"]


def group(r):
    return r["market"], r["side"], r["segment"]


def fold(rows, year):
    training = [r for r in rows if int(r["year"]) < year]
    test = [r for r in rows if int(r["year"]) == year]
    if training and test:
        assert max(r["date"] for r in training) < min(r["date"] for r in test)
    resolved = [r for r in training if not int(r["push"])]
    n = len(resolved)
    avg = sum(float(r["outcome"]) - float(r["p_market"]) for r in resolved) / n if n else 0.
    push = (len(training) - n) / len(training) if training else 0.
    return n, avg, avg * n / (n + 200), push, test


def check_prediction(r, pred, delta, push):
    assert all(pred[c] == r[c] for c in r if c != "profit")
    p = min(.999, max(.001, float(r["p_market"]) + delta))
    expected = (round(delta, 6), round((1 - push) * p, 7), round((1 - push) * (1 - p), 7), round(push, 7))
    actual = tuple(float(pred[c]) for c in ("calibration_offset", "model_p_win", "model_p_loss", "model_p_push"))
    assert actual == expected, (key(r), actual, expected)


def replay(controls, fits, predictions, games, master, formula):
    groups = defaultdict(list)
    for r in controls:
        gid, market, side = key(r)
        g, row = games[gid], master[gid]
        assert g["game_state"] in ("OFF", "FINAL")
        assert (g["game_date"], g["away_team_abbr"], g["home_team_abbr"], g["season"]) == (
            r["date"], r["away"], r["home"], int(r["year"]))
        assert label(market, side, int(g["home_score"]), int(g["away_score"]), row) == (
            float(r["outcome"]), int(r["push"]))
        groups[group(r)].append(r)
    expected = {key(r) for r in controls if int(r["year"]) in YEARS}
    forecast = {key(r): r for r in predictions}
    assert len(set(map(key, controls))) == len(controls) and set(forecast) == expected
    assert len(forecast) == len(predictions) == 9236
    stored = {(group(r), int(r["prediction_year"])): r for r in fits}
    assert len(stored) == len(fits) == 3 * len(groups) == 66
    counts = []
    for k, rows in sorted(groups.items()):
        for year in YEARS:
            n, avg, delta, push, test = fold(rows, year)
            ref = stored[k, year]
            assert (int(ref["training_nonpush"]), float(ref["train_mean_residual"]),
                    float(ref["shrunken_probability_delta"]), int(ref["test_count"])) == (
                        n, round(avg, 6), round(delta, 6), len(test))
            for r in test:
                check_prediction(r, forecast[key(r)], delta, push)
            counts.append(dict(season_end=year, market=k[0], side=k[1], segment=k[2],
                               training_decisive=n, verified_sides=len(test)))
    assert sum(r["verified_sides"] for r in counts) == len(forecast)
    sample = []
    for gid, market, side in sorted(forecast):
        if side not in ("home", "over"):
            continue
        row = master[gid]
        r = forecast[gid, market, side]
        other = forecast[gid, market, "under" if market == "OU" else "away"]
        pr = float(r["model_p_push"])
        assert pr == float(other["model_p_push"]) and pr < 1 and r["push"] == other["push"]
        p, opposite = [float(x["model_p_win"]) / (1 - pr) for x in (r, other)]
        assert 0 < p < 1 and 0 < opposite < 1
        assert abs(float(r["p_market"]) + float(other["p_market"]) - 1) < 1e-12
        d = date.fromisoformat(r["date"])
        sample.append(dict(gid=gid, market=market, year=int(r["year"]), role=row["validation_role"],
                           day=d, week=d - timedelta(days=d.weekday()), y=int(float(r["outcome"])),
                           push=int(r["push"]), model=p, baseline=float(r["p_market"]), push_p=pr,
                           gap=abs(p + opposite - 1), formula=gid in formula,
                           split=market == "PL" and source.source_relation(row) != "same_row",
                           line=float(row["total_line"]) if market == "OU" else None,
                           sbr=market == "OU" and row["total_snapshot"] == "historical_current_page"))
    assert len({(r["gid"], r["market"]) for r in sample}) == len(sample) == 4618
    assert all(r["role"] == ("holdout_2025" if r["year"] == 2025 else "development") for r in sample)
    return counts, sample


def calibration(y, p):
    """Unpenalized logistic fit. Complete or quasi-separation has no finite MLE."""
    x = logit(p)
    if len(set(y)) < 2 or np.ptp(x) == 0:
        return None, None
    if max(x[y == 0]) <= min(x[y == 1]) or max(x[y == 1]) <= min(x[y == 0]):
        return None, None
    design = np.column_stack([np.ones(len(p)), x])
    beta = np.array([0., 0.])
    for _ in range(100):
        mu = expit(design @ beta)
        info = design.T @ ((mu * (1 - mu))[:, None] * design)
        if np.linalg.cond(info) > 1e12:
            return None, None
        step = np.linalg.solve(info, design.T @ (y - mu))
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            return tuple(beta)
    return None, None


def clustered(delta, weeks):
    assert len(weeks) == len(delta) > 0
    weeks = np.asarray(weeks)
    block = sorted(set(weeks))
    g = len(block)
    if g < 2:
        return {}
    estimate = np.mean(delta)
    omitted = [np.mean(delta[weeks != w]) for w in block]
    result = dict(omit_min=min(omitted), omit_max=max(omitted))
    sums = [np.sum(delta[weeks == w] - estimate) for w in block]
    se = np.linalg.norm(sums) * np.sqrt(g / (g - 1)) / len(delta)
    if se > 1e-15:
        width = t.ppf(.975, g - 1) * se
        result.update(low=estimate - width, high=estimate + width,
                      p_raw=2 * t.sf(abs(estimate / se), g - 1))
    return result


def score(rows, market, season, scenario):
    decisive = [r for r in rows if not r["push"]]
    weeks = [r["week"] for r in decisive]
    g = len(set(weeks))
    out = dict(market=market, season=season, scenario=scenario, games=len(rows),
               dates=len({r["day"] for r in rows}), pushes=len(rows) - len(decisive),
               decisive=len(decisive), weeks=g, inference="none" if g < 2 else "fragile" if g < 12 else "12+ weeks")
    if not decisive:
        return out
    y = np.array([r["y"] for r in decisive])
    out["observed"] = y.mean()
    loss = {}
    for name in ("model", "baseline"):
        p = np.array([r[name] for r in decisive])
        assert np.all((p > 0) & (p < 1))
        loss[name] = -np.where(y, np.log(p), np.log1p(-p))
        out[name + "_log"] = loss[name].mean()
        out[name + "_brier"] = np.mean((p - y) ** 2)
        out[name + "_bias"] = np.mean(p - y)
        out[name + "_intercept"], out[name + "_slope"] = calibration(y, p)
    delta = loss["model"] - loss["baseline"]
    out["difference"] = delta.mean()
    out.update(clustered(delta, weeks))
    return out


def diagnostic(rows, market, season):
    out = dict(market=market, season=season, games=len(rows))
    if rows:
        out.update(max_abs_gap=max(r["gap"] for r in rows), mean_abs_gap=np.mean([r["gap"] for r in rows]),
                   gap_above_1e_minus_6=sum(r["gap"] > 1e-6 for r in rows))
    if market == "OU":
        for label, whole in (("whole", True), ("half", False)):
            sub = [r for r in rows if r["line"].is_integer() == whole]
            out[label + "_n"] = len(sub)
            if sub:
                out[label + "_positive"] = sum(r["push_p"] > 0 for r in sub)
                out[label + "_expected"] = sum(r["push_p"] for r in sub)
                out[label + "_actual"] = sum(r["push"] for r in sub)
    return out


def csv_report(rows):
    keys = list(dict.fromkeys(k for row in rows for k in row))
    stream = io.StringIO()
    w = csv.DictWriter(stream, fieldnames=keys, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: f"{v:.10g}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()})
    return stream.getvalue()


def render(counts, sample):
    primary, sensitivity, diagnostics, tests = [], [], [], {}
    exclusions = {
        "OU": {"without_Mar2_SBR": lambda r: r["sbr"], "without_BUF_PIT": lambda r: r["gid"] == "2024020057"},
        "PL": {"without_formula": lambda r: r["formula"], "same_source_and_row": lambda r: r["split"]},
    }
    for market in MARKETS:
        chosen = [r for r in sample if r["market"] == market]
        for season in (*YEARS, "2024+2025"):
            group_rows = [r for r in chosen if (r["year"] >= 2024 if season == "2024+2025" else r["year"] == season)]
            result = score(group_rows, market, season, "all")
            primary.append(result)
            diagnostics.append(diagnostic(group_rows, market, season))
            if season == "2024+2025":
                tests[market] = result
            for name, omit in exclusions.get(market, {}).items():
                keep = [r for r in group_rows if not omit(r)]
                sensitivity.append(dict(removed=len(group_rows)-len(keep), **score(keep, market, season, name)))
    adjusted = holm({k: v.get("p_raw", 1.) for k, v in tests.items()})
    for market in MARKETS:
        tests[market]["p_holm"] = adjusted[market]
    return {"day0_forward_" + name + ".csv": csv_report(rows)
            for name, rows in (("replay", counts), ("metrics", primary), ("diagnostics", diagnostics),
                               ("sensitivity", sensitivity))}
