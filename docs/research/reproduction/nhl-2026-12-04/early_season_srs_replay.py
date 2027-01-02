"""Compare archived early-season strengths with a league-wide goal-margin fit."""
import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np

from partial_date_forecast_contracts import ROOT


def audit(package):
    pins = json.loads((ROOT.parent.parent / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    member, = [name for name in pins["members"] if "WALK_FORWARD_SEGMENT_PREDICTIONS" in name]
    with zipfile.ZipFile(package) as archive:
        predictions = archive.read(member)
        schedule = json.loads(archive.read("nhl_validation/data/raw/modern_nhl_schedule.json"))
    assert hashlib.sha256(predictions).hexdigest() == pins["members"][member]
    games = [g for g in schedule if g["season"] == 2024 and g["game_type"] == "R"
             and g["game_state"] in ("OFF", "FINAL")]
    teams = sorted({g[side + "_team_abbr"] for g in games for side in ("home", "away")})
    assert len(games) == len({g["game_id"] for g in games}) == 1312 and len(teams) == 32
    design = np.zeros((len(games) + 1, len(teams)))
    margin = np.zeros(len(games) + 1)
    for i, game in enumerate(games):
        design[i, teams.index(game["home_team_abbr"])] = 1
        design[i, teams.index(game["away_team_abbr"])] = -1
        margin[i] = game["home_score"] - game["away_score"]
    design[-1, :] = 1
    ratings, _, rank, _ = np.linalg.lstsq(design, margin, rcond=None)
    assert rank == 32 and abs(sum(ratings)) < 1e-10
    observations = defaultdict(dict)
    for row in csv.DictReader(io.StringIO(predictions.decode("utf-8-sig"))):
        if row["season_end"] != "2025" or row["srs_input_regime"] != "previous_season":
            continue
        for side in ("away", "home"):
            team = row[side + "_abbr"]
            key = row["game_id"]
            value = float(row[side + "_model_srs"])
            assert row[side + "_srs_source_season"] == "2024"
            assert observations[team].setdefault(key, value) == value
    assert len(observations) == 32
    for team, games_for_team in sorted(observations.items()):
        source = "ARI" if team == "UTA" else team
        estimated = float(ratings[teams.index(source)])
        largest_error = max(abs(value - estimated) for value in games_for_team.values())
        assert largest_error < 1e-8
        yield [team, source, len(games_for_team), f"{estimated:.12f}", f"{largest_error:.3g}"]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["team", "prior_team", "distinct_game_sides", "recomputed_srs", "max_abs_error"])
    writer.writerows(audit(Path(sys.argv[1])))
