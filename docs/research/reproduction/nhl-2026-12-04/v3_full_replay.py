"""Verify the eight V3 ML paths and audit input clocks without issuing forecasts."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits

from league_srs_clock import audit, ledger
from v3_ml_cell_replay import MANIFEST, WALK, replay as cell_replay
from v3_offset_replay import OFFSET, load, replay as offset_replay

PARAMS = dict(max_iter=100, learning_rate=.04, max_leaf_nodes=7, min_samples_leaf=125,
              l2_regularization=7, early_stopping=False, random_state=712)
BOOST = ("GradientResidual", "MarketStructuralGBM")
ERRORS = {"MarketAnchor": "anchor_error", "SegmentChampion": "segment_error",
          **{m: m + "_max_error" for m in ("BaseStructural", "MarketPlatt", "MarketIsotonic", "OffsetLinear")}}
TOL = 1e-8


def boosted(train, test, labels):
    """Fit two estimators on the same physical games, using the price anchor differently."""
    assert train.index.is_unique and test.index.is_unique
    assert train.year.max() < test.year.min() and train.index.intersection(test.index).empty
    y = labels.loc[train.index].to_numpy()
    assert set(y) == {0, 1}
    with threadpool_limits(limits=1):
        residual = HistGradientBoostingRegressor(**PARAMS)
        direct = HistGradientBoostingClassifier(**PARAMS)
        residual.fit(train[OFFSET], y - train.anchor.to_numpy())
        direct.fit(train[OFFSET], y)
        correction = residual.predict(test[OFFSET])
        return {BOOST[0]: (test.anchor.to_numpy() + correction.clip(-.12, .12)).clip(.01, .99),
                BOOST[1]: direct.predict_proba(test[OFFSET])[:, 1]}


def compare(p, ref):
    assert np.shape(p) == np.shape(ref) and np.isfinite(p).all() and np.isfinite(ref).all()
    delta = np.abs(p - ref)
    return int(np.sum(delta >= TOL)), float(delta.max())


def boosts(folder, direct, package):
    z, labels, _, ref = load(folder, direct, package)
    targets = pd.read_csv(folder / WALK, usecols=["game_id", *[k + "_probability" for k in BOOST]])
    targets = targets.set_index("game_id", verify_integrity=True)
    assert targets.index.equals(ref.index)
    # Negative control substitutes only columns available in the prediction CSV.
    # The 2021 seed was never exported in this file. Keep that fold at full precision.
    rounded = z.copy()
    rounded.loc[ref.index, OFFSET] = ref[OFFSET]
    for year in range(2022, 2026):
        train = z[z.year < year]
        test = z[z.year == year]
        assert (ref.loc[test.index, "prediction_fit_through_season"] == year - 1).all()
        exact = boosted(train, test, labels)
        control = boosted(rounded.loc[train.index], rounded.loc[test.index], labels)
        for name in BOOST:
            expected = targets.loc[test.index, name + "_probability"].to_numpy()
            fail, error = compare(exact[name], expected)
            if fail:
                raise ValueError((name, year, fail, error))
            changed, worst = compare(control[name], expected)
            yield dict(season_end=year, model=name, games=len(test), failures=fail, max_error=f"{error:.10g}",
                       rounded_failures=changed, rounded_max_error=f"{worst:.10g}")



def verify_editions(matches):
    """Check if any unselected capture supplies a second identical two-sided price."""
    def price(value):
        return 100 if value == "EVEN" else int(value)

    board = {r["game_id"]: r for r in matches}
    editions, exact = set(), set()
    for row in ledger("historical_market_reference_all_editions"):
        if row["market"] != "Moneyline":
            continue
        assert (row["side1"], row["side2"]) == ("A", "H")
        gid = row["game_id"]
        key = (gid, row["capture_utc"], row["response_sha256"], row["book_event_id"])
        assert key not in editions
        editions.add(key)
        v3 = board[gid]
        if v3["status"] == "NO_V3_ROW":
            continue
        if (price(row["american1"]), price(row["american2"])) == (float(v3["v3_away"]), float(v3["v3_home"])):
            exact.add(key)
    expected = {(r["game_id"], r["capture_utc"], r["response_sha256"], r["book_event_id"])
                for r in matches if r["matching_prices"] == 2}
    assert len(editions) == 232 and {k[0] for k in editions} == board.keys()
    assert exact == expected and len(exact) == 10


def screen(matches, clocks):
    times = {row["game_id"]: row for row in clocks}
    assert len(times) == len(clocks) == len(matches) == len({r["game_id"] for r in matches})
    previous = {}
    for r in ledger("all_editions_previous_game_clock"):
        key = r["game_id"], r["capture_utc"], r["response_sha256"], r["side"]
        assert key not in previous
        previous[key] = r
    sides = {(r["game_id"], r["side"]): r for r in ledger("selected_game_boards") if r["market"] == "Moneyline"}
    for match in matches:
        if match["matching_prices"] != 2:
            continue
        gid = match["game_id"]
        clock = times[gid]
        assert (clock["capture_utc"], clock["date"], clock["role"]) == (
            match["capture_utc"], match["league_date"], match["role"])
        assert clock["regime"] == "current_season_pregame"
        row = {k: match[k] for k in ("game_id", "league_date", "role", "capture_utc", "response_sha256",
                                     "book_event_id", "v3_observation", "v3_book", "v3_snapshot")}
        for side in ("home", "away"):
            quote = sides[gid, side[0].upper()]
            for k in ("capture_utc", "response_sha256", "book_event_id"):
                assert quote[k] == row[k]
            history = previous[gid, row["capture_utc"], row["response_sha256"], side]
            assert history["team"] == quote[side] and history["timing"] == "AFTER_END_MINUTE"
            row[side + "_price_id"] = quote["price_id"]
            row[side + "_previous_end"] = history["end_minute_utc"]
        assert clock["team_clock_pass"] == 1
        status = "LEAGUE_RESULTS_LATE" if clock["late_games"] else "CLOCKS_CLEAR_ONLY"
        yield dict(**row, population=clock["population"], late_games=clock["late_games"],
                   strength_gap_change=clock["gap_delta"], input_status=status,
                   forecast_receipt="UNVERIFIED", enrollment="BLOCKED")


def verify(folder, direct, package, cache):
    # Rerun both earlier checks from the same pinned inputs, never import results as predictions.
    seasons, matches = cell_replay(folder, direct, package, cache)
    verify_editions(matches)
    offsets = list(offset_replay(folder, direct, package))
    assert len(seasons) == 5 and len(offsets) == 4
    models = json.loads((folder / MANIFEST).read_text())["models"]
    assert set(models) == set(ERRORS).union(BOOST) and len(models) == 8
    reports = list(boosts(folder, direct, package))
    for first, second in zip(seasons[1:], offsets):
        assert first["season_end"] == second["season_end"]
        assert first["forecasts"] == second["predictions_per_path"]
        for name, field in ERRORS.items():
            error = (first | second)[field]
            assert 0 <= float(error) < TOL
            reports.append(dict(season_end=first["season_end"], model=name, games=first["forecasts"],
                                failures=0, max_error=error, rounded_failures="", rounded_max_error=""))
    assert len(reports) == len({(r["season_end"], r["model"]) for r in reports}) == 32
    clocks, receipts = audit(direct, package, cache / "NHL_SRS_LEAGUE_CLOCK_20261229T0446Z")
    assert len(receipts) == 105
    return sorted(reports, key=lambda r: (r["season_end"], models.index(r["model"]))), list(screen(matches, clocks))


if __name__ == "__main__":
    annual, pairs = verify(*map(Path, sys.argv[1:]))
    for stream, rows in ((sys.stdout, annual), (sys.stderr, pairs)):
        out = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
