"""Trace league results used by archived structural strength inputs at each quote."""
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
MASTER_SHA = "17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8"
OFFSETS = {"EST": -5, "EDT": -4, "CST": -6, "CDT": -5,
           "MST": -7, "MDT": -6, "PST": -8, "PDT": -7}


def ledger(name):
    with (ROOT / (name + ".csv")).open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def pinned_rows(archive, member, digest):
    with zipfile.ZipFile(archive) as bundle:
        raw = bundle.read(member)
    assert hashlib.sha256(raw).hexdigest() == digest
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))


def end_report(folder, game):
    gid = game["game_id"]
    raw = (folder / (gid + ".htm")).read_bytes()
    receipt = json.loads((folder / (gid + ".json")).read_text())
    assert receipt["status"] == 200 and hashlib.sha256(raw).hexdigest() == receipt["sha256"]
    season = gid[:4] + str(int(gid[:4]) + 1)
    assert receipt["url"] == f"https://www.nhl.com/scores/htmlreports/{season}/GS{gid[4:]}.HTM"
    html = raw.decode("latin1").replace("&nbsp;", " ")
    assert f"Game {gid[-4:]}<" in html
    start, zone, end, end_zone = re.search(
        r"Start (\d+:\d+) ([A-Z]+); End (\d+:\d+) ([A-Z]+)", html
    ).groups()
    assert zone == end_zone
    local = timezone(timedelta(hours=OFFSETS[zone]))
    scheduled = datetime.fromisoformat(game["start_time_utc"]).astimezone(local)
    # NHL reports omit AM/PM. Choose the start closest to the scheduled instant.
    hour, minute = map(int, start.split(":"))
    base = scheduled.replace(hour=hour % 12, minute=minute, second=0)
    actual = min((base + timedelta(hours=h) for h in (-12, 0, 12, 24)),
                 key=lambda candidate: abs(candidate - scheduled))
    assert abs(actual - scheduled) < timedelta(hours=2)
    hour, minute = map(int, end.split(":"))
    finish = actual.replace(hour=hour % 12, minute=minute)
    while finish < actual:
        finish += timedelta(hours=12)
    assert timedelta(hours=1) < finish - actual < timedelta(hours=6)
    return dict(game_id=gid, start_utc=actual.astimezone(timezone.utc).isoformat(),
                end_minute_utc=finish.astimezone(timezone.utc).isoformat(), **receipt)


def fit(games, teams, prior=None):
    """Each game contributes a home-minus-away goal-margin equation."""
    index = {team: i for i, team in enumerate(teams)}
    design = np.zeros((len(games), len(teams)))
    goals = np.zeros(len(games))
    for i, game in enumerate(games):
        design[i, index[game["away_abbr"]]] = -1
        design[i, index[game["home_abbr"]]] = 1
        goals[i] = int(game["home_goals"]) - int(game["away_goals"])
    if prior is None:
        ratings = np.linalg.lstsq(design, goals, rcond=None)[0]
    else:
        ratings = np.linalg.solve(design.T @ design + 5 * np.eye(len(teams)),
                                  design.T @ goals + 5 * prior)
    return dict(zip(teams, ratings - ratings.mean()))


def audit(master, package, reports):
    games = list(pinned_rows(master, "NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv", MASTER_SHA))
    assert len({r["game_id"] for r in games}) == len(games) == 6551
    pins = json.loads((ROOT.parents[1] / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    member, = [name for name in pins["members"] if "WALK_FORWARD_SEGMENT_PREDICTIONS" in name]
    boards = {r["game_id"]: r for r in ledger("selected_game_boards")}
    forecasts = {}
    for row in pinned_rows(package, member, pins["members"][member]):
        if row["game_id"] in boards and row["track"].endswith("_outcome"):
            key = row["game_id"], row["track"]
            assert key not in forecasts
            forecasts[key] = row
    contracts = defaultdict(list)
    for name in ("complete_slate_structural_contracts", "excluded_complete_date_contracts",
                 "partial_date_forecast_contracts"):
        for row in ledger(name):
            contracts[row["game_id"]].append(row)
    clocks = defaultdict(dict)
    for row in ledger("all_editions_previous_game_clock"):
        key = row["game_id"], row["capture_utc"], row["response_sha256"]
        clocks[key][row["side"]] = row["timing"]
    regular = defaultdict(list)
    for row in games:
        if row["game_type"] == "R":
            regular[int(row["season_end"])].append(row)
    evidence, results = {}, []
    for season in (2023, 2024, 2025):
        def team_names(year):
            return sorted({r[s + "_abbr"] for r in regular[year] for s in ("home", "away")})

        teams = team_names(season)
        assert len(teams) == 32 and len(regular[season - 1]) == 1312
        last = fit(regular[season - 1], team_names(season - 1))
        prior = np.array([last["ARI" if team == "UTA" else team] for team in teams])
        for game in games:
            gid = game["game_id"]
            if gid not in boards or int(game["season_end"]) != season:
                continue
            board = boards[gid]
            assert (board["league_date"], board["away"], board["home"]) == (
                game["date"], game["away_abbr"], game["home_abbr"])
            capture = board["capture_utc"]
            digest = board["response_sha256"]
            cutoff = datetime.strptime(capture, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            history = [r for r in regular[season] if r["date"] < game["date"]]
            assert game["feature_cutoff_exclusive"] == game["date"]
            current = game["srs_input_regime"] == "current_season_pregame"
            ratings = fit(history, teams, prior) if current else dict(zip(teams, prior))
            late = set()
            if current:
                for row in history:
                    start = datetime.fromisoformat(row["start_time_utc"])
                    if start < cutoff - timedelta(hours=12):
                        continue
                    source = row["game_id"]
                    if source not in evidence:
                        evidence[source] = end_report(reports, row)
                    finish = datetime.fromisoformat(evidence[source]["end_minute_utc"])
                    if finish + timedelta(minutes=1) > cutoff:
                        late.add(source)
            reduced = ratings
            if late:
                reduced = fit([r for r in history if r["game_id"] not in late], teams, prior)
            home, away = game["home_abbr"], game["away_abbr"]
            gap_change = (ratings[home] - ratings[away]) - (reduced[home] - reduced[away])
            team_clock = clocks[gid, capture, digest]
            assert set(team_clock) == {"home", "away"}
            passed = all(v in ("AFTER_END_MINUTE", "NO_PRIOR_IN_SEASON") for v in team_clock.values())
            assert {r["track"] for r in contracts[gid]} == {"ML_outcome", "PL_outcome", "OU_outcome"}
            matches = []
            for row in contracts[gid]:
                assert (row["capture_utc"], row["response_sha256"]) == (capture, digest)
                forecast = forecasts[gid, row["track"]]
                assert forecast["srs_input_regime"] == game["srs_input_regime"]
                for side in ("home", "away"):
                    team = game[side + "_abbr"]
                    assert forecast[side + "_abbr"] == team
                    for record in (game, forecast):
                        assert abs(float(record[side + "_model_srs"]) - ratings[team]) < 1e-8, gid
                if row.get("contract_status") == "MATCH" or row.get("contract_match") == "1":
                    matches.append(row["track"][:2])
            results.append(dict(game_id=gid, date=game["date"], role=game["validation_role"],
                                population=board["population"], capture_utc=capture,
                                regime=game["srs_input_regime"], team_clock_pass=int(passed),
                                matches=" ".join(sorted(matches)), late_games=" ".join(sorted(late)),
                                gap_delta=f"{gap_change:.10f}"))
    assert len(results) == len(boards) == 218 and len(forecasts) == 654
    return results, list(evidence.values())


if __name__ == "__main__":
    rows, sources = audit(*map(Path, sys.argv[1:]))
    for name, data in (("league_srs_clock", rows), ("league_srs_end_reports", sources)):
        with Path(name + ".csv").open("x", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=data[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
