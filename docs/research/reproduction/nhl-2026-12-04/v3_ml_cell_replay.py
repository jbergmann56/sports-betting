"""Historical V3 market anchor and residual cell audit. No forecast enrollment."""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

from ml_pl_editions_replay import MASTER, ROOT, V3, V3_HASH, implied, indexed
from selected_game_boards import build

MANIFEST = "NHL_ML_MODEL_V3_MANIFEST.json"
POP = "NHL_ML_MODEL_POPULATION_V3.csv"
WALK = "NHL_ML_WALK_FORWARD_PREDICTIONS_2022_2025.csv"
PINS = {
    MANIFEST: "6fafd8aff2efd9f3f8ee10fc01fee20946cb2bef95abf4a57e99fea375acd525",
    POP: "ab3c87bf7a2882ce50b596954abcf93e442dbce97d8ed642f39e4507bbad83fb",
    WALK: "6989cfc1220a52af9f463739013ff02633313ede1fc9c67a0400cf8465c70015",
    "NHL_ML_MODEL_AUTHORITY_V3.json": "a8543cc47d718210f912c9ec6d13a5026bb878e364cab44c15d866430463a7fe",
}
FIELDS = ("phase", "market_role", "odds_band")


def table(path):
    with path.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    result = {r["game_id"]: r for r in rows}
    assert len(rows) == len(result)
    return result


def band(home):
    # Recover only supported ranges. V3 used -150 and -250 in the LESS
    # negative groups, despite the display strings in the archived data.
    if home <= -100:
        if home < -250:
            return "Favorite -250 or shorter"
        return "Favorite -150 to -249" if home < -150 else "Favorite -100 to -149"
    if 100 <= home < 400:
        if home >= 250:
            return "Dog +250-399"
        return "Dog +150-249" if home >= 150 else "Dog +100-149"
    raise ValueError("outside the historical price bands")


def terms(phase, home, away):
    assert abs(away) >= 100
    anchor = implied(home) / (implied(home) + implied(away))
    return anchor, (phase, "Home favorite" if anchor >= .5 else "Home underdog", band(home))


def evidence(history, key):
    parent = 0.
    active = None
    for depth in range(4):
        prefix = key[:depth]
        values = history.get(prefix, ())
        parent = (sum(values) + 125 * parent) / (len(values) + 125)
        if not depth or len(values) >= 75:
            active = prefix, len(values), parent
    return active


def cell(key):
    return " | ".join(f"{k}={v}" for k, v in zip(FIELDS, key)) or "ALL"


def price(board, market, side):
    raw = board[market, side]["american"]
    return 100 if raw == "EVEN" else int(raw)


def compare_board(board, row, old, saved, history):
    ml = board["Moneyline", "A"]
    gid = ml["game_id"]
    for item in (row, old):
        for field, key in (("date", "league_date"), ("home_abbr", "home"), ("away_abbr", "away")):
            assert item[field] == ml[key]
    home, away = (price(board, "Moneyline", side) for side in "HA")
    observed = float(board["Puck Line", "A"]["handicap"])
    result = dict(game_id=gid, league_date=ml["league_date"], role=row["validation_role"],
                  capture_utc=ml["capture_utc"], book_event_id=ml["book_event_id"],
                  response_sha256=ml["response_sha256"], away_ml=away, home_ml=home,
                  away_pl=observed, formula_disagrees=int(observed != (1.5 if away >= -110 else -1.5)),
                  original_pl=old["pl_eligible"], v3_pl=row["pl_eligible"],
                  v3_observation=row["ml_direct_observation_id"], v3_book=row["ml_direct_selected_book"],
                  v3_snapshot=row["ml_snapshot"], v3_home=row["ml_home"], v3_away=row["ml_away"],
                  matching_prices="", role_change="", band_change="", cell_change="", status="NO_V3_ROW")
    if not saved:
        assert row["ml_eligible"] == "0"
        return result
    assert row["ml_direct_observation_id"] and saved["ml_direct_observation_id"] == row["ml_direct_observation_id"]
    _, key = terms(saved["phase"], home, away)
    prefix, _, _ = evidence(history, key)
    result.update(matching_prices=int(home == float(row["ml_home"])) + int(away == float(row["ml_away"])),
                  role_change=int(key[1] != saved["market_role"]), band_change=int(key[2] != saved["odds_band"]),
                  cell_change=int(cell(prefix) != saved["champion_cell"]), status="SOURCE_COMPARISON_ONLY")
    return result


def replay(folder, direct, package, cache):
    for name, pin in PINS.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == pin
    config = json.loads((folder / MANIFEST).read_text())
    assert (config["minimum_leaf_games"], config["shrinkage_games"]) == (75, 125)
    assert tuple(config["selected_schema"]) == FIELDS and config["master_sha256"] == V3_HASH
    population, saved = table(folder / POP), table(folder / WALK)
    pins = json.loads((ROOT.parents[1] / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    with ZipFile(package) as z:
        old = indexed(z, MASTER)
    with ZipFile(direct) as z:
        assert hashlib.sha256(z.read(V3)).hexdigest() == V3_HASH
        master = indexed(z, V3)
    assert old.keys() == master.keys()
    assert population.keys() == {g for g, r in master.items() if r["ml_eligible"] == "1"}
    assert saved.keys() == {g for g, r in population.items() if int(r["season_end"]) > 2021}
    boards = defaultdict(dict)
    verified = build(cache)
    with (ROOT / "selected_game_boards.csv").open() as f:
        assert verified == list(csv.DictReader(f))
    for r in verified:
        boards[r["game_id"]][r["market"], r["side"]] = r
    history = defaultdict(list)
    seasons, matches = [], []
    for year in range(2021, 2026):
        cohort = [g for g in population if int(population[g]["season_end"]) == year]
        updates, diffs = [], []
        edges = week_changes = 0
        for gid in cohort:
            row, p = master[gid], population[gid]
            phase = ("Playoffs" if row["game_type"] == "P" else
                     "Weeks 1-7" if int(row["analysis_week"]) <= 7 else "Week 8+ regular")
            week_changes += row["game_type"] == "R" and (int(row["season_week"]) <= 7) != (int(row["analysis_week"]) <= 7)
            home, away = float(row["ml_home"]), float(row["ml_away"])
            edges += home in (-150, -250)
            anchor, key = terms(phase, home, away)
            for record in ([p, saved[gid]] if year > 2021 else [p]):
                for field in ("season_end", "date", "away_abbr", "home_abbr", "ml_source", "ml_snapshot",
                              "ml_direct_observation_id", "ml_direct_selected_book"):
                    assert record[field] == row[field], (gid, field)
                assert (float(record["ml_home"]), float(record["ml_away"])) == (home, away)
                assert (record["phase"], record["odds_band"]) == (phase, key[2]), gid
                assert abs(float(record["anchor"]) - anchor) < 1e-8
            if year > 2021:
                ref = saved[gid]
                assert ref["market_role"] == key[1] and int(ref["prediction_fit_through_season"]) == year - 1
                assert ref["selected_schema_fields"] == "+".join(FIELDS)
                prefix, count, shift = evidence(history, key)
                assert cell(prefix) == ref["champion_cell"] and count == int(ref["champion_evidence_n"])
                assert ref["champion_backoff_level"] == ("+".join(FIELDS[:len(prefix)]) or "global")
                diffs.append((abs(anchor - float(ref["MarketAnchor_probability"])),
                              abs(anchor + shift - float(ref["SegmentChampion_probability"]))))
            if year < 2025:
                assert p["target"] == row["home_win"]
                updates.append((key, int(p["target"]) - anchor))
        for gid, board in boards.items():
            if int(master[gid]["season_end"]) == year:
                matches.append(compare_board(board, master[gid], old[gid], saved.get(gid), history))
        for key, residual in updates:
            for depth in range(4):
                history[key[:depth]].append(residual)
        assert all(max(pair) < 1e-8 for pair in diffs)
        seasons.append(dict(season_end=year, role=population[cohort[0]]["evaluation_status"],
                            rows=len(cohort), forecasts=len(diffs), boundary_rows=edges, week_changes=week_changes,
                            anchor_error=f"{max(a for a,b in diffs):.6g}" if diffs else "",
                            segment_error=f"{max(b for a,b in diffs):.6g}" if diffs else ""))
    assert len(matches) == 218
    return seasons, matches


if __name__ == "__main__":
    annual, comparison = replay(*map(Path, sys.argv[1:]))
    for report in annual:
        print(json.dumps(report), file=sys.stderr)
    writer = csv.DictWriter(sys.stdout, fieldnames=comparison[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(comparison)
