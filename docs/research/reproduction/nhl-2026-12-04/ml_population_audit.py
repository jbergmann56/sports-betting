"""Audit the later ML V3 population ledger and its target-season coverage."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path


REQUIRED = {
    "game_id", "season_end", "ml_away", "ml_home", "anchor", "ml_snapshot",
    "ml_direct_selected_book", "ml_direct_observation_id", "model_observation_id",
    "outcome_used_for_market_selection",
}
TARGET_SEASONS = {"2023", "2024", "2025"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit(path: Path) -> dict[str, object]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = sorted(REQUIRED - set(reader.fieldnames or ()))
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        rows = list(reader)
    duplicate_games = len(rows) - len({row["game_id"] for row in rows})
    duplicate_observations = len(rows) - len({row["model_observation_id"] for row in rows})
    invalid_prices = []
    inferred_outcomes = []
    for number, row in enumerate(rows, start=2):
        try:
            if not all(math.isfinite(float(row[field])) for field in ("ml_away", "ml_home", "anchor")):
                invalid_prices.append(number)
        except ValueError:
            invalid_prices.append(number)
        if row["outcome_used_for_market_selection"] not in {"0", "False", "false"}:
            inferred_outcomes.append(number)
    target = [row for row in rows if row["season_end"] in TARGET_SEASONS]
    direct_target = [row for row in target if row["ml_direct_observation_id"]]
    return {
        "audit": "NHL-ML-V3-POPULATION-AUDIT-2026-12-04",
        "path": str(path),
        "sha256": sha256(path),
        "rows": len(rows),
        "unique_game_ids": len({row["game_id"] for row in rows}),
        "unique_model_observation_ids": len({row["model_observation_id"] for row in rows}),
        "duplicate_game_rows": duplicate_games,
        "duplicate_observation_rows": duplicate_observations,
        "season_rows": dict(sorted(Counter(row["season_end"] for row in rows).items())),
        "evaluation_statuses": dict(sorted(Counter(row.get("evaluation_status", "") for row in rows).items())),
        "target_seasons": sorted(TARGET_SEASONS),
        "target_rows": len(target),
        "target_direct_selected_rows": len(direct_target),
        "target_snapshot_statuses": dict(sorted(Counter(row["ml_snapshot"] for row in direct_target).items())),
        "target_capture_time_unknown_rows": sum(row["ml_snapshot"] == "capture_time_unknown" for row in direct_target),
        "target_inferred_outcome_rows": sum(row["outcome_used_for_market_selection"] not in {"0", "False", "false"} for row in target),
        "invalid_price_rows": invalid_prices,
        "inferred_outcome_rows": inferred_outcomes,
        "wager_id_rows": sum(bool(row.get("wager_id", "")) for row in rows),
        "production_authority_changed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("population_csv", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.population_csv), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
