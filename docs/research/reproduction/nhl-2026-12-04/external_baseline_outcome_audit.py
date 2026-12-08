"""Score exact external-baseline outcomes after a final official snapshot.

This is a research-only diagnostic.  It joins unauthenticated PuckCast ML
forecasts to exact official team pairs, computes probability diagnostics, and
never reads quoted odds or creates EV, Kelly, authorization, or P&L.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def audit(puckcast_path: Path, official_score_path: Path) -> dict[str, object]:
    puckcast = load(puckcast_path)
    official = load(official_score_path)
    games = official.get("games", [])
    final_states = {"OFF", "FINAL", "OVER"}
    final = [game for game in games if game.get("gameState") in final_states]
    game_map = {
        (game.get("awayTeam", {}).get("abbrev"), game.get("homeTeam", {}).get("abbrev")): game
        for game in final
    }
    rows: list[dict[str, object]] = []
    missing: list[dict[str, object]] = []
    for forecast in puckcast.get("forecasts", []):
        if forecast.get("market") != "ML":
            continue
        away = forecast.get("away")
        home = forecast.get("home")
        home_p = forecast.get("home_p")
        key = (away, home)
        if not isinstance(home_p, (int, float)) or not 0 <= float(home_p) <= 1:
            missing.append({"away": away, "home": home, "reason": "INVALID_HOME_PROBABILITY"})
            continue
        game = game_map.get(key)
        if game is None:
            missing.append({"away": away, "home": home, "reason": "NO_EXACT_FINAL_OFFICIAL_GAME"})
            continue
        away_score = game["awayTeam"]["score"]
        home_score = game["homeTeam"]["score"]
        actual_home = int(home_score > away_score)
        p = float(home_p)
        clipped = min(max(p, 1e-15), 1 - 1e-15)
        rows.append({
            "game_id": game.get("id"),
            "away": away,
            "home": home,
            "home_p": p,
            "actual_home_win": actual_home,
            "brier": (p - actual_home) ** 2,
            "log_loss": -(actual_home * math.log(clipped) + (1 - actual_home) * math.log(1 - clipped)),
            "correct_at_0_5": bool((p >= 0.5) == bool(actual_home)),
        })

    eligible = bool(games) and len(final) == len(games) and bool(rows) and not missing
    return {
        "audit": "NHL-EXTERNAL-BASELINE-OUTCOME-AUDIT-2026-12-04",
        "provider": puckcast.get("provider"),
        "slate_date": puckcast.get("slate_date"),
        "source_url": puckcast.get("source_url"),
        "source_kind": puckcast.get("source_kind"),
        "forecast_rows": len([x for x in puckcast.get("forecasts", []) if x.get("market") == "ML"]),
        "official_games": len(games),
        "final_games": len(final),
        "matched_rows": len(rows),
        "missing_matches": missing,
        "rows": rows,
        "metrics": {
            "brier": sum(row["brier"] for row in rows) / len(rows) if rows else None,
            "log_loss": sum(row["log_loss"] for row in rows) / len(rows) if rows else None,
            "accuracy": sum(row["correct_at_0_5"] for row in rows) / len(rows) if rows else None,
        },
        "eligible_for_outcome_evaluation": eligible,
        "disposition": "RESEARCH_ONLY_UNAUTHENTICATED_EXTERNAL_BASELINE; NO_PROMOTION",
        "production_authority_changed": False,
        "missing_data_policy": "UNVERIFIED_EXTERNAL_SOURCE_REMAINS_RESEARCH_ONLY",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--puckcast", type=Path, required=True)
    parser.add_argument("--official-score", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.puckcast, args.official_score), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
