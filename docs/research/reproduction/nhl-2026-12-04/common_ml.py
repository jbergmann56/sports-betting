"""Paired retrospective ML forecasts. No refitting, issuance claims, or native outcomes."""
import csv
import itertools
from collections import Counter
from decimal import Decimal
from hashlib import sha256

import numpy as np

import day0_forward as f
import day0_training_window as windows
import v3_phase_calibration as v3
from v3_ml_cell_replay import PINS, WALK

TARGET = ("OffsetLinear", "SegmentChampion")
REFERENCE = ("Day0_short", "Day0_expanded")
PATHS = ("Market", *TARGET, *REFERENCE)
PHASES = ("all", *v3.PHASES[:2])
PROTOCOL = "92335195424b391c5dcc5277da62a018537fc6e45d3c79ea05bf7bde4bf8a9f9"


def regular(path):
    with path.open(encoding="utf-8-sig") as stream:
        rows = [r for r in csv.DictReader(stream) if r["season_end"] == "2024" and r["game_type"] == "R"]
    keyed = {r["game_id"]: r for r in rows}
    assert len(keyed) == len(rows)
    return keyed


def align(v, raw, day):
    assert day["year"] == 2024 and day["market"] == "ML" and not day["push"]
    assert v["game_id"] == day["gid"] and v["ml_eligible"] == "1"
    assert v["game_type"] == "R" and v["season_end"] == "2024"
    assert v["validation_role"] == day["role"] == "development"
    assert v["date"] == day["day"].isoformat()
    assert day["week"].weekday() == 0 and 0 <= (day["day"] - day["week"]).days < 7
    assert v["ml_source"] == "SportsbookReview dated multi-book page"
    assert len(v["ml_direct_source_page_sha256"]) == 64 and v["ml_direct_observation_id"]
    assert v["ml_snapshot"] in ("opening_fallback", "historical_latest_pregame_consistent")
    for name in ("game_id", "date", "season_end", "game_type", "away_abbr", "home_abbr", "ml_source",
                 "ml_snapshot", "ml_direct_selected_book", "ml_direct_observation_id", "ml_direct_source_page_sha256",
                 "ml_direct_selected_snapshot_type", "ml_eligible", "validation_role"):
        assert raw[name] == v[name], name
    for name in ("ml_home", "ml_away", "home_win", "analysis_week", "home_goals", "away_goals"):
        assert Decimal(raw[name]) == Decimal(v[name]), name
    assert int(v["home_win"]) == day["y"] == int(Decimal(v["home_goals"]) > Decimal(v["away_goals"]))
    h, a = (v3.implied(float(raw["ml_" + side])) for side in ("home", "away"))
    market = h / (h + a)
    assert abs(day["baseline"] - market) < 1e-12
    assert abs(float(v["MarketAnchor_probability"]) - market) < 1e-8
    result = dict(gid=v["game_id"], day=day["day"], week=day["week"], y=day["y"],
                  phase=v3.phase(v), book=v["ml_direct_selected_book"], fallback=v["ml_snapshot"] == "opening_fallback",
                  Market=market, Day0_short=day["short"], Day0_expanded=day["model"])
    result.update({k: float(v[k + "_probability"]) for k in TARGET})
    assert all(0 < result[k] < 1 for k in PATHS)
    return result


def cohort(db, downloads, recovered, folder):
    f.local(f.HERE.parents[1] / "decisions/2026-12-29-nhl-common-ml-protocol.md", PROTOCOL)
    direct = recovered / "NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    assert sha256(direct.read_bytes()).hexdigest() == "508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2"
    for name, digest in PINS.items():
        assert sha256((folder / name).read_bytes()).hexdigest() == digest
    # Prior verifiers pin the original master, direct observation selection and both Day-0 generators.
    _, playoffs = v3.cohort(folder, direct)
    assert len(playoffs) == 88
    effects, verified = windows.verify(db, downloads, recovered)
    for name, body in windows.render(effects, verified).items():
        assert (f.HERE / name).read_text(encoding="utf8") == body
    day = [r for r in verified if r["market"] == "ML" and r["year"] == 2024]
    walk = regular(folder / WALK)
    raw = regular(downloads / "NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv")
    assert len(raw) == 1312 and len(walk) == len(day) == 1310
    assert {r["gid"] for r in day} == set(walk)
    assert set(raw) - set(walk) == {"2023020691", "2023021164"}
    for k in set(raw) - set(walk):
        assert raw[k]["ml_eligible"] == "0" and not raw[k]["ml_home"] and not raw[k]["ml_away"]
    rows = [align(walk[r["gid"]], raw[r["gid"]], r) for r in day]
    assert Counter(r["phase"] for r in rows) == {PHASES[1]: 326, PHASES[2]: 984}
    assert len({r["book"] for r in rows}) == 6 and sum(r["fallback"] for r in rows) == 2
    assert len({r["week"] for r in rows}) == 28
    return rows


def loss(y, p):
    return -np.where(y, np.log(p), np.log1p(-p))


def metrics(rows, phase):
    y = np.array([r["y"] for r in rows])
    market = np.array([r["Market"] for r in rows])
    base = loss(y, market)
    for model in PATHS:
        p = np.array([r[model] for r in rows])
        intercept, slope = f.calibration(y, p)
        values = loss(y, p)
        yield dict(phase=phase, model=model, games=len(y), dates=len({r["day"] for r in rows}),
                   weeks=len({r["week"] for r in rows}), observed=y.mean(), mean_p=p.mean(), bias=np.mean(p-y),
                   brier=np.mean((p-y)**2), log_loss=values.mean(), versus_market=np.mean(values-base),
                   intercept=intercept, slope=slope)


def omit(rows, delta):
    assert len(rows) == len(delta)
    groups = [("week", w) for w in sorted({r["week"] for r in rows})]
    groups += [("book", b) for b in sorted({r["book"] for r in rows})]
    groups += [("fallback", True)]
    for name, value in groups:
        keep = np.array([r[name] != value for r in rows])
        assert 0 < keep.sum() < len(rows)
        yield dict(exclude=name, value=value, removed=len(rows)-keep.sum(),
                   remaining=keep.sum(), difference=delta[keep].mean())


def compare(rows):
    assert len({r["gid"] for r in rows}) == len(rows)
    estimates, sensitivity = [], []
    y = np.array([r["y"] for r in rows])
    losses = {m: loss(y, np.array([r[m] for r in rows])) for m in PATHS}
    for a, b in itertools.product(TARGET, REFERENCE):
        delta = losses[a] - losses[b]
        summary = dict(v3=a, day0=b, difference=delta.mean())
        summary.update(f.clustered(delta, [r["week"] for r in rows]))
        exclusions = list(omit(rows, delta))
        for key in ("book", "week", "fallback"):
            values = [e["difference"] for e in exclusions if e["exclude"] == key]
            summary[key + "_min"] = min(values)
            summary[key + "_max"] = max(values)
        assert abs(summary["week_min"] - summary["omit_min"]) < 1e-12
        assert abs(summary["week_max"] - summary["omit_max"]) < 1e-12
        for phase, field in zip(PHASES[1:], ("early", "later")):
            summary[field] = delta[[r["phase"] == phase for r in rows]].mean()
        estimates.append(summary)
        sensitivity.extend(dict(v3=a, day0=b, **e) for e in exclusions)
    adj = f.holm({i: r.get("p_raw", 1.) for i, r in enumerate(estimates)})
    for i, r in enumerate(estimates):
        r["holm_p"] = adj[i]
        r["estimable"] = "p_raw" in r
    return estimates, sensitivity


def render(rows):
    results, omitted = compare(rows)
    # Descriptive phase checks only. Do not expand the four planned tests.
    phase_checks = []
    for phase in PHASES[1:]:
        subset = [r for r in rows if r["phase"] == phase]
        y = np.array([r["y"] for r in subset])
        for a, b in itertools.product(TARGET, REFERENCE):
            av, bv = (loss(y, np.array([r[m] for r in subset])) for m in (a, b))
            delta = av - bv
            for field in ("book", "week"):
                levels = sorted({r[field] for r in subset})
                reduced = [delta[[r[field] != value for r in subset]].mean() for value in levels]
                phase_checks.append(dict(phase=phase, v3=a, day0=b, exclude=field, count=len(levels),
                                         full=delta.mean(), smallest=min(reduced), largest=max(reduced),
                                         sign_changes=sum(val*delta.mean() < 0 for val in reduced)))
    summary = [item for phase in PHASES for item in metrics(
        [r for r in rows if phase == "all" or r["phase"] == phase], phase)]
    return {"common_ml_" + key + ".csv": f.csv_report(data) for key, data in (
        ("metrics", summary), ("comparisons", results), ("sensitivity", omitted), ("phase_checks", phase_checks))}
