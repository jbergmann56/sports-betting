"""V3 phase calibration audit. Archived moneylines only, no operative model fit."""
import csv
import io
import json
from collections import defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from zipfile import ZipFile

import numpy as np
from scipy.special import expit, logit
from scipy.stats import t

from ml_pl_editions_replay import BOOKS, OBS, ROOT, V3, V3_HASH, implied, indexed, select_book, verify_selection
from v3_ml_cell_replay import MANIFEST, PINS, WALK
from v3_ml_validation_check import holm, paired

PROTOCOL = "b2dd44ea8f38a3daccd294650f8a13becb7910b2a71587c501788f30f13dd7fc"
OBS_HASH = "a09cb6ab0922afb225cb2112595bba50672807638cf215f1699482fed8243278"
PHASES = ("Weeks 1-7", "Week 8+ regular", "Playoffs")
MODELS = ("MarketAnchor", "OffsetLinear")


def protocol():
    path = ROOT.parents[1] / "decisions/2026-12-29-nhl-v3-phase-protocol.md"
    if sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != PROTOCOL:
        raise ValueError("Changed phase protocol")


def phase(row):
    assert row["season_end"] == "2024" and row["prediction_fit_through_season"] == "2023"
    assert row["evaluation_status"] == "Forward validation" and row["validation_role"] == "development"
    assert row["game_type"] in ("P", "R") and row["is_postseason"] == str(int(row["game_type"] == "P"))
    key = PHASES[2] if row["game_type"] == "P" else PHASES[int(int(row["analysis_week"]) > 7)]
    assert key == row["phase"]
    assert (row["srs_input_regime"] == "previous_season") == (key == PHASES[0])
    assert row["feature_cutoff_exclusive"] == row["date"]
    for side in ("home", "away"):
        stamp = row[side + "_history_through"]
        assert not stamp or date.fromisoformat(stamp) < date.fromisoformat(row["date"])
    return key


def cohort(folder, direct):
    protocol()
    for name in (WALK, MANIFEST, "NHL_ML_MODEL_AUTHORITY_V3.json"):
        assert sha256((folder / name).read_bytes()).hexdigest() == PINS[name]
    with ZipFile(direct) as source:
        assert sha256(source.read(V3)).hexdigest() == V3_HASH
        assert sha256(source.read(OBS)).hexdigest() == OBS_HASH
        master = {k: r for k, r in indexed(source, V3).items() if r["season_end"] == "2024"}
        ledger = indexed(source, OBS, "model_observation_id")
    assert json.loads((folder / MANIFEST).read_text())["master_sha256"] == V3_HASH
    by_game = defaultdict(list)
    for obs in ledger.values():
        if obs["game_id"] in master:
            by_game[obs["game_id"]].append(obs)
    eligible = {k for k, r in master.items() if r["ml_eligible"] == "1"}
    assert len(master) == 1400 and len(eligible) == 1398
    with (folder / WALK).open(encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["season_end"] == "2024"]
    assert len(rows) == len(eligible) and {r["game_id"] for r in rows} == eligible
    assert len({r["ml_direct_observation_id"] for r in rows}) == len(rows)
    data = defaultdict(list)
    for r in rows:
        gid = r["game_id"]
        key = phase(r)
        for col in ("date", "home_abbr", "away_abbr", "game_type", "analysis_week", "home_win",
                    "ml_snapshot", "ml_direct_observation_id", "ml_direct_selected_book"):
            assert r[col] == master[gid][col]
        for col in ("ml_home", "ml_away"):
            assert Decimal(r[col]) == Decimal(master[gid][col])
        assert verify_selection(master[gid], ledger[r["ml_direct_observation_id"]])
        book, fallback = select_book(by_game[gid])
        assert book == r["ml_direct_selected_book"] and fallback == (r["ml_snapshot"] == "opening_fallback")
        home, away = (implied(float(r["ml_" + s])) for s in ("home", "away"))
        a, b = (float(r[m + "_probability"]) for m in MODELS)
        assert 0 < a < 1 and 0 < b < 1 and abs(home / (home + away) - a) < 1e-8
        assert r["home_win"] in ("0", "1")
        data[key].append((r["date"], int(r["home_win"]), a, b, book, fallback))
    assert [len(data[k]) for k in PHASES] == [326, 984, 88]
    assert sum(x[-1] for group in data.values() for x in group) == 2
    return data, [r for r in rows if r["game_type"] == "P"]


def calibration(y, p, groups):
    """Logistic calibration with intercept and week-clustered scores."""
    y, p, groups = map(np.asarray, (y, p, groups))
    assert y.shape == p.shape == groups.shape and np.all((p > 0) & (p < 1))
    assert set(y) <= {0, 1}
    codes, inv = np.unique(groups, return_inverse=True)
    g = len(codes)
    x = np.column_stack((np.ones(len(y)), logit(p)))
    if g < 2 or np.linalg.matrix_rank(x) < 2 or len(set(y)) < 2:
        return None
    beta = np.array([0., 1.])
    for _ in range(50):
        mu = expit(x @ beta)
        info = x.T @ ((mu * (1 - mu))[:, None] * x)
        if np.linalg.cond(info) > 1e12:
            return None
        scores = (y - mu)[:, None] * x
        step = np.linalg.solve(info, scores.sum(axis=0))
        if np.max(np.abs(step)) < 1e-11:
            break
        beta += step
    else:
        return None
    blocks = np.zeros((g, 2))
    np.add.at(blocks, inv, scores)
    influences = np.linalg.solve(info, blocks.T)
    se = np.sqrt(g / (g - 1) * np.sum(influences[1] ** 2))
    if not np.isfinite(se) or se <= 0:
        return None
    width = t.ppf(.975, g - 1) * se
    slope = beta[1]
    return beta[0], (slope, slope - width, slope + width, 2 * t.sf(abs(slope - 1) / se, g - 1))


def summarize(data):
    metrics, tests, sensitivity = [], [], []
    for key in PHASES:
        rows = sorted(data[key])
        days, y, a, b, books, fallback = map(np.asarray, zip(*rows))
        blocks = np.array([(date.fromisoformat(d).toordinal() - 1) // 7 for d in days])
        weeks = np.unique(blocks)
        base = dict(phase=key, games=len(y), weeks=len(weeks), fragile=len(weeks) < 12)
        def record(model, name, result):
            point, low, high, prob = result if result is not None else (None,) * 4
            tests.append(dict(**base, model=model, contrast=name, estimate=point, low=low, high=high,
                              p=prob, status="ok" if result is not None else "not estimable"))
        losses = []
        for model, p in zip(MODELS, (a, b)):
            loss = -np.log(np.where(y == 1, p, 1 - p))
            losses.append(loss)
            fit = calibration(y, p, blocks)
            bias = paired(100 * (p - y), blocks)
            record(model, "bias_pp_vs_0", bias)
            record(model, "slope_vs_1", fit[1] if fit else None)
            metrics.append(dict(**base, model=model, start=days[0], end=days[-1], wins=y.sum(),
                                observed=y.mean(), mean_p=p.mean(), bias_pp=bias[0],
                                intercept=fit[0] if fit else None, slope=fit[1][0] if fit else None,
                                brier=np.mean((p-y)**2), log_loss=loss.mean()))
        delta = losses[1] - losses[0]
        record(MODELS[1], "log_loss_minus_MarketAnchor", paired(delta, blocks))
        options = [("all", np.ones(len(y), dtype=bool)), ("exclude_opening", ~fallback)]
        options += [("omit_" + book, books != book) for book in BOOKS]
        for rule, keep in options:
            leave = [delta[keep & (blocks != w)].mean() for w in weeks if np.any(keep & (blocks == w))]
            sensitivity.append(dict(phase=key, sample=rule, games=keep.sum(),
                                    market=losses[0][keep].mean(), offset=losses[1][keep].mean(),
                                    delta=delta[keep].mean(),
                                    brier_delta=((b-y)**2 - (a-y)**2)[keep].mean(),
                                    omit_week_min=min(leave), omit_week_max=max(leave)))
    assert len(tests) == 15
    adj = holm({i: r["p"] if r["p"] is not None else 1. for i, r in enumerate(tests)})
    for i, r in enumerate(tests):
        r["holm"] = adj[i] if r["p"] is not None else None
    return {"metrics": metrics, "tests": tests, "sensitivity": sensitivity}


def playoff_influence(rows):
    """Exploratory leave-one-series and leave-one-team checks, outside the test family."""
    series = defaultdict(set)
    games = []
    for r in rows:
        assert phase(r) == PHASES[2]
        pair = tuple(sorted([r["away_abbr"], r["home_abbr"]]))
        code = r["game_id"][:-1]
        assert code[-2] == r["playoff_round"] and len(set(pair)) == 2
        series[code].add(pair)
        games.append((code, pair, int(r["home_win"]), *(float(r[m + "_probability"]) for m in MODELS)))
    assert len(games) == 88 and len(series) == 15 and all(len(x) == 1 for x in series.values())
    teams = sorted({team for _, pair, *_ in games for team in pair})
    assert len(teams) == 16
    ids, pairs, y, a, b = map(np.asarray, zip(*games))
    delta = np.log(np.where(y, a, 1-a)) - np.log(np.where(y, b, 1-b))
    masks = [("all", "none", np.ones(len(y), dtype=bool))]
    for code in sorted(series):
        assert 4 <= sum(ids == code) <= 7
        masks.append(("series", code + "_" + "_".join(next(iter(series[code]))), ids != code))
    masks += [("team", team, (pairs != team).all(axis=1)) for team in teams]
    results = []
    for unit, omitted, keep in masks:
        means = [delta[ids == k].mean() for k in np.unique(ids[keep])]
        results.append(dict(omit_unit=unit, omitted=omitted, games=keep.sum(), series=len(means),
                            game_weighted_delta=delta[keep].mean(), equal_series_delta=np.mean(means),
                            series_favor_offset=sum(d < 0 for d in means)))
    return results


def ledgers(folder, direct):
    data, playoffs = cohort(folder, direct)
    tables = summarize(data)
    tables["playoff_influence"] = playoff_influence(playoffs)
    for name, rows in tables.items():
        f = io.StringIO()
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(float(v), 12) if isinstance(v, (float, np.floating)) else v
                             for k, v in row.items()})
        yield "v3_phase_" + name + ".csv", f.getvalue()
