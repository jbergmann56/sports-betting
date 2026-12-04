"""Audit later NHL authority-package coverage without promoting any data.

The package exports are intentionally kept outside Git.  This runner accepts
their paths and the synchronized official target slate, then emits a stable
JSON coverage report.  It never reconstructs a quote or fills a missing field.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Iterable, Mapping


DIRECT_FIELDS = (
    "ml_direct_source_url",
    "ml_direct_source_page_sha256",
    "ml_direct_observation_id",
    "ml_direct_selected_book",
    "ml_direct_sbr_game_id",
    "ml_direct_selected_snapshot_type",
)
TARGET_TO_LABEL = {
    "20222023": "2022-23",
    "20232024": "2023-24",
    "20242025": "2024-25",
}


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _count_complete(records: Iterable[Mapping[str, str]], fields: tuple[str, ...]) -> int:
    return sum(all(record.get(field, "").strip() for field in fields) for record in records)


def audit_ml(walk_forward: Path, target_slate: Path) -> dict[str, object]:
    walk = rows(walk_forward)
    target = rows(target_slate)
    result: dict[str, object] = {
        "walk_forward_sha256": sha256(walk_forward),
        "target_slate_sha256": sha256(target_slate),
        "direct_fields": list(DIRECT_FIELDS),
        "seasons": {},
    }
    for target_season, label in TARGET_TO_LABEL.items():
        target_rows = [row for row in target if row.get("season") == target_season]
        walk_rows = [row for row in walk if row.get("season_label") == label]
        target_ids = {row["nhl_game_id"] for row in target_rows}
        walk_ids = [row["game_id"] for row in walk_rows]
        walk_id_set = set(walk_ids)
        missing_ids = target_ids - walk_id_set
        selected = [
            row for row in walk_rows
            if row.get("ml_direct_match_status") == "direct_observation_selected"
        ]
        complete = [row for row in selected if all(row.get(field, "").strip() for field in DIRECT_FIELDS)]
        result["seasons"][target_season] = {
            "target_games": len(target_ids),
            "walk_forward_games": len(walk_ids),
            "walk_forward_duplicate_ids": sorted({game_id for game_id in walk_ids if walk_ids.count(game_id) > 1}),
            "direct_selected_games": len(selected),
            "direct_provenance_complete_rows": len(complete),
            "missing_walk_forward_game_ids": sorted(missing_ids),
            "target_blocked_rows": sorted(
                row["nhl_game_id"] for row in target_rows
                if row["nhl_game_id"] in missing_ids and row.get("ml_status") == "BLOCKED"
            ),
        }
    return result


def audit_market_exports(pl_csv: Path, total_csv: Path) -> dict[str, object]:
    pl = rows(pl_csv)
    totals = rows(total_csv)
    timing_unverified = [
        row for row in totals
        if "timing unverified" in row.get("quote_provenance_health", "").lower()
    ]
    return {
        "pl_sha256": sha256(pl_csv),
        "pl_rows": len(pl),
        "pl_rows_with_recorded_source_week": sum(
            row.get("week_origin") == "recorded_source_week" for row in pl
        ),
        "total_sha256": sha256(total_csv),
        "total_rows": len(totals),
        "total_rows_timing_unverified": len(timing_unverified),
        "total_rows_with_price": sum(row.get("price_available", "").lower() == "true" for row in totals),
    }


def audit(ml: Path, target: Path, pl: Path, total: Path) -> dict[str, object]:
    return {
        "audit": "NHL-AUTHORITY-PACKAGE-AUDIT-2026-12-04",
        "ml": audit_ml(ml, target),
        "markets": audit_market_exports(pl, total),
        "production_authority_changed": False,
        "missing_data_policy": "BLOCKED_OR_UNSCORED; no quote or probability synthesis",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ml", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--pl", type=Path, required=True)
    parser.add_argument("--total", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.ml, args.target, args.pl, args.total), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
