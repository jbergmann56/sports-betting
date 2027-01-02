"""Verify prior-season goal-rate initialization for four archived OU_price rows."""
import csv
import hashlib
import io
import json
import math
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

from partial_date_forecast_contracts import ROOT


def audit(package):
    pins = json.loads((ROOT.parent.parent / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    member, = [name for name in pins["members"] if "WALK_FORWARD_SEGMENT_PREDICTIONS" in name]
    with zipfile.ZipFile(package) as archive:
        predictions = archive.read(member)
        schedule = json.loads(archive.read("nhl_validation/data/raw/modern_nhl_schedule.json"))
    assert hashlib.sha256(predictions).hexdigest() == pins["members"][member]
    totals = defaultdict(lambda: [0, 0, 0])
    ids = set()
    for game in schedule:
        if game["season"] != 2024 or game["game_type"] != "R" or game["game_state"] not in ("OFF", "FINAL"):
            continue
        if game["home_score"] is None or game["away_score"] is None:
            continue
        assert game["game_id"] not in ids
        ids.add(game["game_id"])
        for side, other in (("home", "away"), ("away", "home")):
            counts = totals[game[side + "_team_abbr"]]
            counts[0] += 1
            counts[1] += game[side + "_score"]
            counts[2] += game[other + "_score"]
    seen = set()
    for row in csv.DictReader(io.StringIO(predictions.decode("utf-8-sig"))):
        if row["track"] != "OU_price" or row["total_source_row"] not in {"2599", "2601", "2613", "2614"}:
            continue
        assert row["game_id"] not in seen
        seen.add(row["game_id"])
        assert row["srs_input_regime"] == "previous_season" and row["prior_missing"] == "0"
        assert all(row[k] == "2024" for k in ("base_fit_through_season", "base_calibration_through_season",
                                              "prediction_fit_through_season"))
        for side in ("away", "home"):
            team = row[side + "_abbr"]
            source = "ARI" if team == "UTA" else team
            games, gf, ga = totals[source]
            assert games == 82 and row[side + "_srs_source_season"] == "2024"
            assert math.isclose(float(row[side + "_gf"]), gf / games, abs_tol=1e-8)
            assert math.isclose(float(row[side + "_ga"]), ga / games, abs_tol=1e-8)
            assert float(row[side + "_model_srs"]) == float(row[side + "_prior_season_srs"])
            yield [row["game_id"], row["total_source_row"], side, team, source, games, gf, ga,
                   row[side + "_gf"], row[side + "_ga"], row[side + "_model_srs"]]
    assert len(seen) == 4


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("game_id workbook_row side team rate_source_team prior_games prior_gf prior_ga forecast_gf_rate forecast_ga_rate prior_srs".split())
    writer.writerows(audit(Path(sys.argv[1])))
