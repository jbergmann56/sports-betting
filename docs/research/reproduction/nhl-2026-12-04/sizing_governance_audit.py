"""Audit later NHL package sizing fields without certifying a sizing method.

The package rows are model/evidence records, not a reconciled portfolio.  This
audit only inventories sizing-related fields and their populated values.  It
does not calculate Kelly, infer stake, or approve production authorization.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Iterable


CATEGORIES = {
    "full_kelly": re.compile(r"full.?kelly", re.IGNORECASE),
    "adjusted_kelly": re.compile(r"adjusted.?kelly", re.IGNORECASE),
    "recommended_kelly": re.compile(r"recommended.?kelly", re.IGNORECASE),
    "stake": re.compile(r"stake|wager.?amount", re.IGNORECASE),
    "probability_uncertainty": re.compile(r"uncert|iqr|interval|std|variance", re.IGNORECASE),
    "exposure": re.compile(r"exposure|open.?risk", re.IGNORECASE),
    "dependence": re.compile(r"depend|correl|covar", re.IGNORECASE),
    "portfolio": re.compile(r"portfolio|joint", re.IGNORECASE),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _nonblank(rows: Iterable[dict[str, str]], field: str) -> int:
    return sum(bool((row.get(field) or "").strip()) for row in rows)


def _nonzero(rows: Iterable[dict[str, str]], field: str) -> int:
    count = 0
    for row in rows:
        value = (row.get(field) or "").strip()
        if not value:
            continue
        try:
            if float(value) != 0.0:
                count += 1
        except ValueError:
            if value.lower() not in {"false", "no", "n/a", "na", "none"}:
                count += 1
    return count


def audit(path: Path, market: str) -> dict[str, object]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        fields = reader.fieldnames or []
    inventory: dict[str, list[dict[str, object]]] = {}
    for category, pattern in CATEGORIES.items():
        category_fields = [field for field in fields if pattern.search(field)]
        inventory[category] = [
            {
                "field": field,
                "nonblank": _nonblank(rows, field),
                "nonzero_or_nontrivial": _nonzero(rows, field),
            }
            for field in category_fields
        ]
    missing = [category for category, values in inventory.items() if not values]
    return {
        "market": market,
        "input": str(path),
        "input_sha256": sha256(path),
        "rows": len(rows),
        "field_inventory": inventory,
        "missing_governance_categories": missing,
        "sizing_certified": False,
        "production_authorization_changed": False,
        "disposition": "RESEARCH_ONLY_SIZING_BLOCKED",
    }


def run(ml: Path, pl: Path, ou: Path) -> dict[str, object]:
    return {
        "audit": "NHL-SIZING-GOVERNANCE-AUDIT-2026-12-04",
        "markets": {
            "ML": audit(ml, "ML"),
            "PL": audit(pl, "PL"),
            "OU": audit(ou, "OU"),
        },
        "required_for_certification": [
            "calibrated_probability_uncertainty",
            "available_book_prices",
            "open_exposures",
            "within_game_and_across_game_dependence",
            "chronological_out_of_sample_log_growth_and_drawdowns",
        ],
        "production_authority_changed": False,
        "missing_data_policy": "BLOCKED_OR_UNSCORED; no Kelly, stake, P&L, or portfolio inference",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ml", type=Path, required=True)
    parser.add_argument("--pl", type=Path, required=True)
    parser.add_argument("--ou", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.ml, args.pl, args.ou), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
