"""Grade the frozen December 29 A3.11 moneyline panel after official verification.

Adjudicate the NHL final and actual start against their original receipt bytes
before submitting a row. This module validates joins and calculates scores.
It neither retrieves evidence nor grades an incomplete slate.
"""

from datetime import datetime
from hashlib import sha256
import json
from math import fsum, log, log1p, isfinite
import re

PANEL_SHA256 = "4cacbb1aa7d26f17f6b855b9575cbccbd4a0968ce909c5af15e80bf0467c00ff"
FIRST_RECEIPT_SHA256 = "f81aca1cbaa93b7889958be9a0ca0899a15c4d2a7896bfcc1ffd6a9818260c76"
GAME_COUNT = 11
LEAGUE_DATE = "2026-12-29"
RECEIPT_FIELDS = ("actual_start_sha256", "official_final_sha256")
METHODS = ("momentum_home", "preliminary_home", "game_day_home", "neutral")


def timestamp(value):
    """Return an aware timestamp suitable for absolute comparisons."""
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("A timestamp must include its UTC offset")
    return parsed


def identity(value):
    if type(value) not in (int, str) or not re.fullmatch(r"[1-9][0-9]{9}", str(value)):
        raise ValueError("Invalid official NHL game ID")
    return str(value)


def frozen_panel(panel_bytes, receipt_bytes):
    """Load the original preliminary, first Momentum and game-day editions."""
    if sha256(panel_bytes).hexdigest() != PANEL_SHA256:
        raise ValueError("Unexpected frozen publisher panel digest")
    if sha256(receipt_bytes).hexdigest() != FIRST_RECEIPT_SHA256:
        raise ValueError("Unexpected first-receipt digest")
    panel = json.loads(panel_bytes)["A3_11_Dec29"]
    chronology = json.loads(receipt_bytes)["chronology"]
    primary_capture = max(
        timestamp(chronology["momentum_received_utc"]),
        timestamp(chronology["puckcast_received_utc"]),
    )
    sensitivity_capture = timestamp(panel["gameday_puckcast_receipt_utc"])
    return panel["forecast_rows"], primary_capture, sensitivity_capture


def evaluate(panel_bytes, receipt_bytes, official_finals):
    """Compare equal-game home-win scores on complete, verified official finals.

    An official row has game_id, date, away, home, scheduled_utc,
    actual_start_utc, status="FINAL", away_goals, home_goals,
    actual_start_sha256 and official_final_sha256. Supply the NHL's official
    final score including overtime or the recorded shootout goal.
    """
    panel, primary_capture, sensitivity_capture = frozen_panel(panel_bytes, receipt_bytes)
    games = {identity(row["id"]): row for row in panel}
    if len(panel) != GAME_COUNT or len(games) != GAME_COUNT:
        raise ValueError("Frozen schedule must contain 11 distinct games")

    verified = {}
    late_sensitivity = set()
    for row in official_finals:
        game = identity(row["game_id"])
        if game not in games or game in verified:
            raise ValueError("Unexpected or duplicate official game")
        forecast = games[game]
        if (row["date"], row["away"], row["home"]) != (
            LEAGUE_DATE, forecast["away"], forecast["home"]
        ):
            raise ValueError("Official matchup differs from the frozen schedule")
        scheduled = timestamp(row["scheduled_utc"])
        actual = timestamp(row["actual_start_utc"])
        if scheduled != timestamp(forecast["scheduled_utc"]):
            raise ValueError("Schedule revision requires adjudication")
        deadline = min(scheduled, actual)
        if primary_capture >= deadline:
            raise ValueError("A primary publisher receipt missed the pregame cutoff")
        if sensitivity_capture >= deadline:
            late_sensitivity.add(game)
        if any(not re.fullmatch(r"[0-9a-f]{64}", row[k]) for k in RECEIPT_FIELDS):
            raise ValueError("Official start and final receipts are required")
        away, home = row["away_goals"], row["home_goals"]
        if row["status"] != "FINAL" or any(
            type(goals) is not int or goals < 0 for goals in (away, home)
        ) or away == home:
            raise ValueError("Expected an adjudicated NHL official final")
        verified[game] = home > away

    missing = sorted(games.keys() - verified.keys())
    if missing:
        return {"expected": GAME_COUNT, "verified": len(verified), "missing": missing, "scores": None}

    methods = [key for key in METHODS if key != "game_day_home" or not late_sensitivity]
    losses = {method: {"brier": [], "log_loss": []} for method in methods}
    for game, forecast in sorted(games.items()):
        event = verified[game]
        for key in methods:
            probability = 0.5 if key == "neutral" else forecast[key]
            if type(probability) not in (int, float) or not (
                isfinite(probability) and 0 < probability < 1
            ):
                raise ValueError("Invalid finite home-win probability")
            losses[key]["brier"].append((probability - event) ** 2)
            losses[key]["log_loss"].append(-log(probability) if event else -log1p(-probability))
    scores = {
        method: {metric: fsum(values) / GAME_COUNT for metric, values in result.items()}
        for method, result in losses.items()
    }
    comparisons = (
        ("momentum_home", "preliminary_home"),
        ("momentum_home", "neutral"),
        ("preliminary_home", "neutral"),
        ("momentum_home", "game_day_home"),
        ("game_day_home", "preliminary_home"),
        ("game_day_home", "neutral"),
    )
    differences = {
        f"{first}_minus_{second}": {
            metric: scores[first][metric] - scores[second][metric] for metric in scores[first]
        }
        for first, second in comparisons
        if first in scores and second in scores
    }
    return {
        "expected": GAME_COUNT,
        "verified": GAME_COUNT,
        "missing": [],
        "home_wins": sum(verified.values()),
        "late_game_day_sensitivity": sorted(late_sensitivity),
        "scores": scores,
        "differences": differences,
    }
