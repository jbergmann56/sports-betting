"""Independent replay of the archived OU_outcome schema without strength inputs."""
import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import defaultdict
from datetime import datetime
from itertools import groupby
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from scipy.special import ndtr

ROOT = Path(__file__).resolve().parent
MASTER = "outputs/nhl_rebuild_2025/NHL_DB_CLEAN_REBUILT_2025.csv"
SCHEDULE = "nhl_validation/data/raw/modern_nhl_schedule.json"


def read_inputs(package):
    pins = json.loads((ROOT.parents[1] / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    member, = [n for n in pins["members"] if "WALK_FORWARD_SEGMENT_PREDICTIONS" in n]
    with zipfile.ZipFile(package) as archive:
        raw = json.loads(archive.read(SCHEDULE))
        with io.TextIOWrapper(archive.open(MASTER), encoding="utf-8-sig") as stream:
            weeks = {int(r["game_id"]): int(r["analysis_week"]) for r in csv.DictReader(stream)}
        saved = {}
        with io.TextIOWrapper(archive.open(member), encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                if row["track"] == "OU_outcome":
                    key = int(row["game_id"])
                    assert key not in saved and row["champion_fields"] == "phase+forecast_gap_band"
                    assert float(row["line"]) == 6.5 and row["champion_schema"] == "0"
                    saved[key] = row
    assert len(weeks) == 6551 and len(saved) == 4198
    return raw, weeks, saved


def training_frame(raw, weeks):
    eastern = ZoneInfo("America/New_York")
    games = []
    for game in raw:
        if not (2020 <= game["season"] <= 2025 and game["game_type"] in ("R", "P")
                and game["game_state"] in ("OFF", "FINAL")):
            continue
        date = datetime.fromisoformat(game["game_time"]).astimezone(eastern).date()
        games.append((date, game["game_id"], game))
    games.sort()
    prior = {}
    records = []
    for season, group in groupby(games, key=lambda item: item[2]["season"]):
        history = defaultdict(list)
        regular = defaultdict(list)
        first = None
        for date, gid, game in group:
            first = first or date
            week = 1 + (date - first).days // 7 if season == 2020 else weeks[gid]
            playoffs = game["game_type"] == "P"
            early = 1 <= week <= 7 and not playoffs
            attack = defense = rest = 0
            missing = False
            updates = []
            for side, other in (("home", "away"), ("away", "home")):
                team = game[side + "_team_abbr"]
                previous = history[team]
                assert not previous or previous[-1][0] < date
                lookup = "ARI" if team == "UTA" else team
                missing |= lookup not in prior
                if early or not previous:
                    gf, ga = prior.get(lookup, (3., 3.))
                else:
                    recent = previous[-10:]
                    gf = sum(g[1] for g in recent) / len(recent)
                    ga = sum(g[2] for g in recent) / len(recent)
                attack += gf
                defense += ga
                rest += min(5, (date - previous[-1][0]).days) if previous else 3
                goals = game[side + "_score"], game[other + "_score"]
                updates.append((team, goals))
            for team, goals in updates:
                history[team].append((date, *goals))
                if not playoffs:
                    regular[team].append(goals)
            phase = "Playoffs" if playoffs or week > 90 else ("Weeks 1-7" if early else "Week 8+ regular")
            inputs = [attack, defense, rest, early, playoffs, missing]
            total = game["home_score"] + game["away_score"]
            records.append((season, gid, phase, inputs, total))
        prior = {team: np.mean(scores, axis=0) for team, scores in regular.items()}
    return records


def total_parameters(features, goals, seasons):
    """Standardized ridge with unpenalized intercept and prior-fold calibration."""
    raw = np.full(len(goals), np.nan)
    mean = np.full(len(goals), np.nan)
    sd = np.full(len(goals), np.nan)
    for year in range(2021, 2026):
        train = seasons < year
        test = seasons == year
        scale = features[train].std(axis=0)
        scale[scale == 0] = 1
        x = (features - features[train].mean(axis=0)) / scale
        intercept = goals[train].mean()
        coeff = np.linalg.solve(x[train].T @ x[train] + 10 * np.eye(x.shape[1]),
                                x[train].T @ (goals[train] - intercept))
        raw[test] = intercept + x[test] @ coeff
        if year == 2021:
            errors = goals[train] - (intercept + x[train] @ coeff)
        else:
            old = train & (seasons >= 2021)
            errors = goals[old] - raw[old]
        mean[test] = np.maximum(.1, raw[test] + errors.mean())
        sd[test] = errors.std(ddof=1)
    return mean, sd


def total_forecasts(features, goals, seasons):
    mean, sd = total_parameters(features, goals, seasons)
    edges = np.arange(42) - 0.5
    cdf = ndtr((edges - mean[:, None]) / sd[:, None])
    masses = np.maximum(np.diff(cdf, axis=1), 1e-15)
    anchor = masses[:, 7:].sum(axis=1) / masses.sum(axis=1)
    return mean, anchor


def residual_adjustment(errors, fields):
    """Rebuild the frozen hierarchical shrinkage and minimum-cell fallback."""
    parent = shift = 0.
    count = 0
    for depth in range(len(fields) + 1):
        values = errors.get(fields[:depth], ())
        n = len(values)
        parent = (sum(values) + 100 * parent) / (n + 100)
        if n >= 50:
            count, shift = n, parent
    return count, shift


def replay(package):
    raw, weeks, saved = read_inputs(package)
    records = training_frame(raw, weeks)
    years, ids, phases, vectors, goals = zip(*records)
    seasons = np.asarray(years)
    goals = np.asarray(goals)
    forecasts, anchors = total_forecasts(np.asarray(vectors, dtype=float), goals, seasons)
    bands = np.searchsorted([-1, -.5, .5, 1], forecasts - 6.5, side="right")
    result = {}
    for year in (2023, 2024, 2025):
        # Build only the archived schema, using previous years' errors.
        errors = defaultdict(list)
        for i in np.flatnonzero((seasons >= 2021) & (seasons < year)):
            for key in ((), (phases[i],), (phases[i], bands[i])):
                errors[key].append(float(goals[i] >= 7) - anchors[i])
        for i in np.flatnonzero(seasons == year):
            count, shift = residual_adjustment(errors, (phases[i], bands[i]))
            row = saved[ids[i]]
            assert row["phase"] == phases[i] and int(row["champion_evidence_n"]) == count
            assert int(row["prediction_fit_through_season"]) == year - 1
            probability = np.clip(anchors[i] + shift, .01, .99)
            differences = [abs(value - float(row[field])) for field, value in (
                ("total_forecast", forecasts[i]), ("anchor", anchors[i]),
                ("SegmentChampion_probability", probability))]
            assert max(differences) < 1e-8, (ids[i], differences)
            result[str(ids[i])] = (year, *differences)
    assert len(result) == len(saved)
    return result


def timing_rows(result):
    with (ROOT / "league_srs_clock.csv").open(encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            if "OU" not in row["matches"].split():
                continue
            game = row["game_id"]
            season, _, _, error = result[game]
            team_pass = row["team_clock_pass"] == "1"
            yield dict(game_id=game, date=row["date"], season_end=season, role=row["role"],
                       capture_utc=row["capture_utc"], structural_clock_pass=int(team_pass),
                       common_clock_pass=int(team_pass and not row["late_games"]),
                       absolute_replay_error=f"{error:.3g}")


if __name__ == "__main__":
    result = replay(Path(sys.argv[1]))
    for season in (2023, 2024, 2025):
        sample = [v[1:] for v in result.values() if v[0] == season]
        print(season, len(sample), np.max(sample, axis=0), file=sys.stderr)
    rows = list(timing_rows(result))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
