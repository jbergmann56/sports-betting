"""Replay archived ML and PL schemas and compare their input editions."""
import csv
import hashlib
import io
import json
import sys
import zipfile
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import median

from price_totals_replay import V3, V3_HASH, implied
from structural_totals_replay import MASTER, ROOT, residual_adjustment

BASE = "outputs/nhl_segments_2025/NHL_BASE_OOS_PSEUDO_HISTORY_2021_2025.csv"
OBS = "NHL_ML_DIRECT_BOOK_OBSERVATION_LEDGER.csv"
FIELDS = {"ml": ("ml_away", "ml_home"), "pl": ("pl_away", "pl_price_away", "pl_price_home")}
SCHEMAS = {
    "ML_outcome": "phase+rating_direction+strength_gap_band",
    "PL_outcome": "phase+forecast_gap_band",
    "ML_price": "phase+price_role+odds_band",
    "PL_price": "phase+price_role+forecast_gap_band",
}


def indexed(archive, name, key="game_id"):
    result = {}
    with io.TextIOWrapper(archive.open(name), encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            assert row[key] and row[key] not in result
            result[row[key]] = row
    return result


BOOKS = ("draftkings", "fanduel", "betmgm", "caesars", "bet365", "bet_rivers_co")


def plausible_pairs(rows, edition):
    probabilities = {}
    for row in rows:
        home = float(row["ml_home_" + edition] or 0)
        away = float(row["ml_away_" + edition] or 0)
        if min(abs(home), abs(away)) < 100:
            continue
        total = implied(home) + implied(away)
        if .98 <= total <= 1.25:
            assert row["book"] not in probabilities
            probabilities[row["book"]] = implied(home) / total
    return probabilities


def select_book(rows):
    opening = plausible_pairs(rows, "open")
    reference = median(opening.values())
    latest = plausible_pairs(rows, "latest")
    retained = {book: p for book, p in latest.items() if abs(p - reference) <= .08}
    assert set(retained) == {r["book"] for r in rows if r["latest_pregame_consistent"] == "1"}
    assert set(opening) == {r["book"] for r in rows if r["opening_pair_plausible"] == "1"}
    fallback = len(retained) < 2
    choices = opening if fallback else retained
    center = median(choices.values())
    winner = min(choices, key=lambda book: (abs(choices[book] - center), BOOKS.index(book)))
    return winner, fallback


def exact_distance_check(rows, fallback, winner):
    """Hold the candidate set fixed and change only median-distance arithmetic."""
    edition = "open" if fallback else "latest"
    eligible = "opening_pair_plausible" if fallback else "latest_pregame_consistent"
    probabilities = {}
    for row in rows:
        if row[eligible] != "1":
            continue
        home = implied(Fraction(row["ml_home_" + edition]))
        away = implied(Fraction(row["ml_away_" + edition]))
        probabilities[row["book"]] = home / (home + away)
    center = median(probabilities.values())
    distance = {book: abs(p - center) for book, p in probabilities.items()}
    nearest = [book for book in BOOKS if book in distance and distance[book] == min(distance.values())]
    assert winner in nearest
    return abs(probabilities[nearest[0]] - probabilities[winner])


def verify_selection(row, observation):
    for column, source in (("game_id", "game_id"), ("date", "game_date_eastern"),
                           ("away_abbr", "away_abbr"), ("home_abbr", "home_abbr"),
                           ("ml_direct_selected_book", "book"), ("ml_direct_sbr_game_id", "sbr_game_id"),
                           ("ml_direct_source_url", "source_url"), ("ml_direct_source_page_sha256", "source_page_sha256")):
        assert row[column] == observation[source] and row[column]
    snapshot = {"historical_latest_pregame_consistent": "latest", "opening_fallback": "open"}[row["ml_snapshot"]]
    assert observation["observation_eligible"] == "1" and observation["outcome_used_for_selection"] == "0"
    for side in FIELDS["ml"]:
        assert Decimal(row[side]) == Decimal(observation[side + "_" + snapshot])
    return datetime.fromisoformat(row["start_time_utc"]) == datetime.fromisoformat(observation["start_time_utc"])


def compare(master, newer, observations):
    assert len(master) == len(newer) == 6551 and master.keys() == newer.keys()
    counts = defaultdict(Counter)
    by_game = defaultdict(list)
    for observation in observations.values():
        by_game[observation["game_id"]].append(observation)
    for gid, original in master.items():
        row = newer[gid]
        for key in ("season_end", "date", "away_abbr", "home_abbr", "analysis_week"):
            assert row[key] == original[key]
        for market, fields in FIELDS.items():
            report = counts[market, int(row["season_end"])]
            old = original[market + "_eligible"] == "1"
            new = row[market + "_eligible"] == "1"
            assert not old or new
            if not new:
                continue
            report["v3"] += 1
            provenance = {row[f + "_audit_provenance"] for f in fields}
            report["mixed_side_labels"] += len(provenance) > 1
            if old:
                report["original"] += 1
                changed = any(Decimal(row[f]) != Decimal(original[f]) for f in fields)
                report["terms_changed"] += changed
                if original[market + "_source"] != row[market + "_source"]:
                    report["source_changed"] += 1
            else:
                report["added"] += 1
            if market == "ml" and row["ml_direct_observation_id"]:
                book, fallback = select_book(by_game[gid])
                assert book == row["ml_direct_selected_book"], (gid, book, row["ml_direct_selected_book"])
                assert fallback == (row["ml_snapshot"] == "opening_fallback")
                delta = exact_distance_check(by_game[gid], fallback, book)
                report["tie_changes"] += delta > 0
                report["max_tie_delta"] = max(report["max_tie_delta"], float(delta))
                match = verify_selection(row, observations[row["ml_direct_observation_id"]])
                report["direct"] += 1
                report["opening"] += row["ml_snapshot"] == "opening_fallback"
                report["start_mismatch"] += not match
                if not match:
                    print("Start-time mismatch", gid, file=sys.stderr)
    return counts


def odds_band(price):
    if price >= 100:
        return ("dog", bisect_right([150, 250, 400], price))
    assert price <= -100
    return ("favorite", bisect_right([150, 250], -price))


def inputs(row, base, track):
    week = int(row["analysis_week"])
    phase = "Playoffs" if row["game_type"] == "P" or week > 90 else ("Weeks 1-7" if week <= 7 else "Week 8+ regular")
    if track == "ML_outcome":
        strength = float(base["strength_diff"])
        direction = -1 if strength < -.25 else int(strength > .25)
        return float(base["base_home_probability"]), (phase, direction, bisect_right([.5, 1], abs(strength))), 0.
    if track == "ML_price":
        home, away = float(row["ml_home"]), float(row["ml_away"])
        anchor = implied(home) / (implied(home) + implied(away))
        return anchor, (phase, anchor >= .5, odds_band(home)), 0.
    line = -float(row["pl_away"]) if track == "PL_price" else -1.5
    assert abs(line) == 1.5
    gap = bisect_right([-1, -.5, .5, 1], float(base["margin_forecast"]) + line)
    if track == "PL_outcome":
        return float(base["base_home_minus1_5"]), (phase, gap), line
    home, away = float(row["pl_price_home"]), float(row["pl_price_away"])
    return implied(home) / (implied(home) + implied(away)), (phase, line < 0, gap), line


def replay_track(track, master, base, saved, counts):
    market = track[:2].lower()
    errors = defaultdict(list)
    checked = set()
    for year in range(2021, 2026):
        updates = []
        for gid, row in master.items():
            if int(row["season_end"]) != year:
                continue
            if track.endswith("_price") and row[market + "_eligible"] != "1":
                continue
            assert int(base[gid]["base_fit_through_season"]) == year - 1
            anchor, fields, line = inputs(row, base[gid], track)
            if year >= 2023:
                ref = saved[gid]
                assert int(ref["prediction_fit_through_season"]) == year - 1
                assert ref["champion_fields"] == SCHEMAS[track] and ref["phase"] == fields[0]
                assert float(ref["line"] or 0) == line and abs(float(ref["anchor"]) - anchor) < 1e-8
                n, shift = residual_adjustment(errors, fields)
                assert n == int(ref["champion_evidence_n"]), (gid, track, n, ref["champion_evidence_n"])
                value = min(.99, max(.01, anchor + shift))
                diff = abs(value - float(ref["SegmentChampion_probability"]))
                assert diff < 1e-8, (gid, track, diff)
                checked.add(gid)
                report = counts[market, year]
                kind = track.split("_")[1]
                report[kind + "_rows"] += 1
                report[kind + "_max_error"] = max(report[kind + "_max_error"], diff)
            if year < 2025:
                target = float(int(row["home_goals"]) - int(row["away_goals"]) + line > 0)
                updates.append((fields, target - anchor))
        for fields, error in updates:
            for depth in range(len(fields) + 1):
                errors[fields[:depth]].append(error)
    assert checked == saved.keys()


def audit(package, later):
    pins = json.loads((ROOT.parents[1] / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    assert hashlib.sha256(later.read_bytes()).hexdigest() == "508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2"
    member, = [name for name in pins["members"] if "WALK_FORWARD_SEGMENT_PREDICTIONS" in name]
    with zipfile.ZipFile(later) as archive:
        assert hashlib.sha256(archive.read(V3)).hexdigest() == V3_HASH
        newer = indexed(archive, V3)
        observations = indexed(archive, OBS, "model_observation_id")
    with zipfile.ZipFile(package) as archive:
        master = indexed(archive, MASTER)
        base = indexed(archive, BASE)
        assert base.keys() == master.keys()
        counts = compare(master, newer, observations)
        saved = defaultdict(dict)
        with io.TextIOWrapper(archive.open(member), encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                if row["track"] in SCHEMAS:
                    rows = saved[row["track"]]
                    assert row["game_id"] not in rows
                    rows[row["game_id"]] = row
    for track in SCHEMAS:
        replay_track(track, master, base, saved[track], counts)
    columns = "original v3 added terms_changed source_changed mixed_side_labels direct opening start_mismatch tie_changes"
    for (market, year), report in sorted(counts.items()):
        row = dict(market=market.upper(), season_end=year)
        row.update({field: report[field] for field in columns.split()})
        row["max_tie_delta"] = f"{report['max_tie_delta']:.10f}" if report["direct"] else ""
        for kind in ("outcome", "price"):
            n = report[kind + "_rows"]
            row[kind + "_rows"] = n
            row[kind + "_max_error"] = f"{report[kind + '_max_error']:.4g}" if n else ""
        yield row


if __name__ == "__main__":
    rows = list(audit(*map(Path, sys.argv[1:])))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
