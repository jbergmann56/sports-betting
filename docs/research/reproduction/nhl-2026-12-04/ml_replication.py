"""Season ending 2025. Retrospective replication of the four archived ML contrasts."""
import csv
import itertools
import json
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

from common_ml import PHASES, REFERENCE, TARGET, PATHS, f, loss, metrics, v3, windows
from v3_ml_cell_replay import PINS, WALK, MANIFEST

PROTOCOL = "dda287a4cf945b2c8f8f4975f9559114a6b8dc9f079f901c12f8664df2ec413b"


def phase(v):
    assert v["prediction_fit_through_season"] == "2024" and v["season_end"] == "2025"
    assert v["evaluation_status"] == "Frozen final test" and v["validation_role"] == "holdout_2025"
    assert v["game_type"] == "R" and v["is_postseason"] == "0"
    assert v["feature_cutoff_exclusive"] == v["date"]
    for side in ("away", "home"):
        stamp = v[side + "_history_through"]
        assert not stamp or stamp < v["date"]
    early = 1 <= int(v["analysis_week"]) <= 7
    assert int(v["analysis_week"]) >= 1 and v["phase"] == PHASES[1 if early else 2]
    assert v["srs_input_regime"] == ("previous_season" if early else "current_season_pregame")
    return v["phase"]


def regular(path):
    with path.open(encoding="utf-8-sig") as stream:
        rows = [r for r in csv.DictReader(stream) if r["season_end"] == "2025" and r["game_type"] == "R"]
    keyed = {r["game_id"]: r for r in rows}
    assert len(keyed) == len(rows)
    return keyed


def align(v, raw, day):
    assert day["year"] == 2025 and day["market"] == "ML" and not day["push"]
    assert v["game_id"] == day["gid"] and v["ml_eligible"] == "1"
    assert v["game_type"] == "R" and v["season_end"] == "2025"
    assert v["validation_role"] == day["role"] == "holdout_2025"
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
                  phase=phase(v), book=v["ml_direct_selected_book"], fallback=v["ml_snapshot"] == "opening_fallback",
                  Market=market, Day0_short=day["short"], Day0_expanded=day["model"])
    result.update({k: float(v[k + "_probability"]) for k in TARGET})
    assert all(0 < result[k] < 1 for k in PATHS)
    return result


def cohort(db, downloads, recovered, folder):
    f.local(f.HERE.parents[1] / "decisions/2026-12-29-nhl-ml-replication-protocol.md", PROTOCOL)
    direct = recovered / "NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    assert sha256(direct.read_bytes()).hexdigest() == "508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2"
    for name, digest in PINS.items():
        assert sha256((folder / name).read_bytes()).hexdigest() == digest
    manifest = json.loads((folder / MANIFEST).read_text())
    assert manifest["master_sha256"] == v3.V3_HASH and manifest["chronology"]["frozen_test"] == 2025
    assert manifest["checks"]["2025_excluded_from_training_for_2025_predictions"]
    with ZipFile(direct) as z:
        assert sha256(z.read(v3.V3)).hexdigest() == v3.V3_HASH
        assert sha256(z.read(v3.OBS)).hexdigest() == v3.OBS_HASH
        master = {gid: r for gid, r in v3.indexed(z, v3.V3).items() if r["season_end"] == "2025"}
        ledger = v3.indexed(z, v3.OBS, "model_observation_id")
    raw = regular(downloads / "NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv")
    walk = regular(folder / WALK)
    assert len(master) == 1398 and len(walk) == 1312
    assert set(raw) == set(walk) == {k for k, r in master.items() if r["game_type"] == "R"}
    assert len({r["ml_direct_observation_id"] for r in walk.values()}) == len(walk)
    candidates = defaultdict(list)
    for r in ledger.values():
        if r["game_id"] in walk:
            candidates[r["game_id"]].append(r)
    for gid, r in walk.items():
        g = master[gid]
        assert v3.verify_selection(g, ledger[r["ml_direct_observation_id"]])
        book, fallback = v3.select_book(candidates[gid])
        assert book == r["ml_direct_selected_book"] and fallback == (r["ml_snapshot"] == "opening_fallback")
        for col in ("game_id", "date", "analysis_week", "away_abbr", "home_abbr", "ml_direct_observation_id",
                    "ml_direct_selected_book", "ml_source", "ml_snapshot", "ml_direct_source_page_sha256",
                    "ml_direct_selected_snapshot_type", "home_win", "validation_role", "ml_eligible"):
            assert r[col] == g[col], (gid, col)
        for col in ("ml_home", "ml_away"):
            assert Decimal(r[col]) == Decimal(g[col])
    effects, verified = windows.verify(db, downloads, recovered)
    for name, body in windows.render(effects, verified).items():
        assert (f.HERE / name).read_text(encoding="utf8") == body
    day = [r for r in verified if r["market"] == "ML" and r["year"] == 2025]
    assert len(day) == len(walk) and {r["gid"] for r in day} == set(walk)
    rows = [align(walk[r["gid"]], raw[r["gid"]], r) for r in day]
    assert Counter(r["phase"] for r in rows) == {PHASES[1]: 314, PHASES[2]: 998}
    assert len({r["book"] for r in rows}) == 6 and sum(r["fallback"] for r in rows) == 16
    return rows


def describe(delta, early):
    assert early.dtype == bool and early.shape == delta.shape and 0 < early.sum() < len(early)
    a, b = delta[early].mean(), delta[~early].mean()
    return dict(games=len(delta), early_n=early.sum(), later_n=(~early).sum(), season=delta.mean(),
                early=a, later=b, change=b-a, pattern=bool(a > 0 and b < 0 and b-a < 0))


def infer(delta, early, weeks):
    """Both phases of a shared calendar week contribute to the same cluster."""
    summary = describe(delta, early)
    assert len(weeks) == len(delta)
    blocks = defaultdict(float)
    for value, is_early, week in zip(delta, early, weeks):
        if is_early:
            blocks[week] -= (value - summary["early"]) / summary["early_n"]
        else:
            blocks[week] += (value - summary["later"]) / summary["later_n"]
    g = len(blocks)
    assert abs(sum(blocks.values())) < 1e-10
    stats = {}
    if g > 1:
        se = np.linalg.norm(list(blocks.values())) * np.sqrt(g/(g-1))
        if se > 1e-15:
            width = t.ppf(.975, g-1)*se
            point = summary["change"]
            stats = dict(low=point-width, high=point+width, p_raw=2*t.sf(abs(point/se), g-1))
    ew, lw = [len({w for w, flag in zip(weeks, early) if flag == state}) for state in (True, False)]
    summary.update(weeks=g, early_weeks=ew, later_weeks=lw, shared_weeks=ew+lw-g,
                   early_fragile=ew < 12, later_fragile=lw < 12)
    return summary, {"change": stats, "season": f.clustered(delta, weeks)}


def analysis(rows):
    assert len(rows) == len({r["gid"] for r in rows})
    assert set(r["phase"] for r in rows) == set(PHASES[1:])
    weeks = [r["week"] for r in rows]
    early = np.array([r["phase"] == PHASES[1] for r in rows])
    y = np.array([r["y"] for r in rows])
    values = {m: loss(y, np.array([r[m] for r in rows])) for m in PATHS}
    groups = [("week", w) for w in sorted(set(weeks))]
    groups += [("book", b) for b in sorted({r["book"] for r in rows})] + [("fallback", True)]
    tests, estimates, sensitivity = [], [], []
    for a, b in itertools.product(TARGET, REFERENCE):
        delta = values[a] - values[b]
        summary, contrasts = infer(delta, early, weeks)
        estimates.append(dict(v3=a, day0=b, **summary))
        for key, result in contrasts.items():
            tests.append(dict(v3=a, day0=b, contrast=key, estimate=summary[key],
                              estimable="p_raw" in result, low=result.get("low"), high=result.get("high"),
                              p_raw=result.get("p_raw")))
        for field, level in groups:
            keep = np.array([r[field] != level for r in rows])
            assert 0 < keep.sum() < len(rows)
            sensitivity.append(dict(v3=a, day0=b, omit=field, value=level, removed=(~keep).sum(),
                                    **describe(delta[keep], early[keep])))
    assert len(tests) == 8
    adjusted = f.holm({i: r["p_raw"] if r["estimable"] else 1. for i, r in enumerate(tests)})
    for i, r in enumerate(tests):
        r["p_holm"] = adjusted[i]
    return tests, estimates, sensitivity


def render(rows):
    tests, estimates, sensitivity = analysis(rows)
    scores = [r for k in PHASES for r in metrics([g for g in rows if k == "all" or g["phase"] == k], k)]
    for score in scores:
        score["fragile"] = score["weeks"] < 12
    return {"ml_replication_" + k + ".csv": f.csv_report(v) for k, v in (
        ("metrics", scores), ("tests", tests), ("phases", estimates), ("sensitivity", sensitivity))}
