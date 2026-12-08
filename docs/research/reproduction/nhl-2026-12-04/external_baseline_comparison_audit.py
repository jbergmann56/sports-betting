"""Compare an external ML baseline with the frozen same-slate model.

Only exact team-pair joins to final official results are scored.  Book prices,
EV, Kelly, authorization and P&L are intentionally outside this diagnostic.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def metrics(rows: list[dict[str, object]], probability_key: str) -> dict[str, float | None]:
    if not rows:
        return {"accuracy_at_0_5": None, "brier": None, "log_loss": None}
    brier = sum((float(row[probability_key]) - int(row["actual_home_win"])) ** 2 for row in rows) / len(rows)
    log_loss = sum(float(row[f"{probability_key}_log_loss"]) for row in rows) / len(rows)
    accuracy = sum(bool(row[f"{probability_key}_correct"]) for row in rows) / len(rows)
    return {"accuracy_at_0_5": accuracy, "brier": brier, "log_loss": log_loss}


def audit(puckcast_path: Path, official_score_path: Path, frozen_model_path: Path) -> dict[str, object]:
    puckcast = load(puckcast_path)
    official = load(official_score_path)
    frozen = load(frozen_model_path)
    games = official.get("games", [])
    final_states = {"OFF", "FINAL", "OVER"}
    final = [game for game in games if game.get("gameState") in final_states]
    outcomes = {
        (game.get("awayTeam", {}).get("abbrev"), game.get("homeTeam", {}).get("abbrev")): int(
            game.get("homeTeam", {}).get("score", 0) > game.get("awayTeam", {}).get("score", 0)
        )
        for game in final
    }
    frozen_rows = {}
    for row in frozen.get("model_rows", []):
        if row.get("market") != "ML" or row.get("model") != "Day-0 Champion":
            continue
        game = str(row.get("game", ""))
        if " @ " not in game:
            continue
        away, home = game.split(" @ ", 1)
        if row.get("selection") == home:
            frozen_rows[(away, home)] = row

    rows: list[dict[str, object]] = []
    missing: list[dict[str, object]] = []
    for forecast in puckcast.get("forecasts", []):
        if forecast.get("market") != "ML":
            continue
        away, home = forecast.get("away"), forecast.get("home")
        key = (away, home)
        if key not in outcomes:
            missing.append({"away": away, "home": home, "reason": "NO_FINAL_OFFICIAL_RESULT"})
            continue
        frozen_row = frozen_rows.get(key)
        if frozen_row is None:
            missing.append({"away": away, "home": home, "reason": "NO_FROZEN_DAY0_HOME_PROBABILITY"})
            continue
        puck_p = float(forecast["home_p"])
        frozen_p = float(frozen_row["p_win"])
        actual = outcomes[key]
        puck_clip = min(max(puck_p, 1e-15), 1 - 1e-15)
        frozen_clip = min(max(frozen_p, 1e-15), 1 - 1e-15)
        rows.append({
            "away": away,
            "home": home,
            "actual_home_win": actual,
            "puckcast_home_p": puck_p,
            "frozen_day0_home_p": frozen_p,
            "puckcast_brier": (puck_p - actual) ** 2,
            "frozen_day0_brier": (frozen_p - actual) ** 2,
            "puckcast_log_loss": -(actual * math.log(puck_clip) + (1 - actual) * math.log(1 - puck_clip)),
            "frozen_day0_log_loss": -(actual * math.log(frozen_clip) + (1 - actual) * math.log(1 - frozen_clip)),
            "puckcast_correct": bool((puck_p >= 0.5) == bool(actual)),
            "frozen_day0_correct": bool((frozen_p >= 0.5) == bool(actual)),
        })
    puck_rows = [{**row, "puckcast_home_p_log_loss": row["puckcast_log_loss"],
                  "puckcast_home_p_correct": row["puckcast_correct"]} for row in rows]
    frozen_rows_scored = [{**row, "frozen_day0_home_p_log_loss": row["frozen_day0_log_loss"],
                           "frozen_day0_home_p_correct": row["frozen_day0_correct"]} for row in rows]
    puck_metrics = metrics(puck_rows, "puckcast_home_p")
    frozen_metrics = metrics(frozen_rows_scored, "frozen_day0_home_p")
    return {
        "audit": "NHL-EXTERNAL-BASELINE-COMPARISON-AUDIT-2026-12-04",
        "provider": puckcast.get("provider"),
        "puckcast_source_url": puckcast.get("source_url"),
        "puckcast_source_kind": puckcast.get("source_kind"),
        "puckcast_published_utc": puckcast.get("published_utc"),
        "frozen_model": frozen.get("metadata", {}).get("notes", {}).get("Frozen model") or "NHL-ML-DAY0-V1-2026-10-25",
        "frozen_model_source_sha256": sha256(frozen_model_path),
        "official_games": len(games),
        "final_games": len(final),
        "matched_rows": len(rows),
        "missing_matches": missing,
        "metrics": {"puckcast": puck_metrics, "frozen_day0": frozen_metrics,
                    "brier_puckcast_minus_frozen": (puck_metrics["brier"] - frozen_metrics["brier"])
                    if puck_metrics["brier"] is not None and frozen_metrics["brier"] is not None else None,
                    "log_loss_puckcast_minus_frozen": (puck_metrics["log_loss"] - frozen_metrics["log_loss"])
                    if puck_metrics["log_loss"] is not None and frozen_metrics["log_loss"] is not None else None},
        "rows": rows,
        "eligible_for_probability_comparison": bool(games) and len(final) == len(games) and bool(rows) and not missing,
        "disposition": "RESEARCH_ONLY_EXTERNAL_COMPARISON; NO_PROMOTION",
        "production_authority_changed": False,
        "missing_data_policy": "UNVERIFIED_EXTERNAL_SOURCE_REMAINS_RESEARCH_ONLY; NO_QUOTE_OR_PNL_INFERENCE",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--puckcast", type=Path, required=True)
    parser.add_argument("--official-score", type=Path, required=True)
    parser.add_argument("--frozen-model", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.puckcast, args.official_score, args.frozen_model), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
