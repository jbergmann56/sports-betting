"""Audit persisted NHL quote fields without promoting them to historical authority."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path


REQUIRED_PROVENANCE_FIELDS = {
    "source_url": "source URL",
    "bookmaker": "explicit bookmaker field",
    "raw_bookmaker_response": "full raw bookmaker response",
    "market_side_quote_id": "market-side quote ID",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(database: Path) -> dict[str, object]:
    connection = sqlite3.connect(f"{database.resolve().as_uri()}?mode=ro", uri=True)
    try:
        columns = [row[1] for row in connection.execute("pragma table_info(market_quotes)")]
        rows = connection.execute(
            """select quote_id,event_id,game_key,quote_cohort_id,quote_captured_utc,
                      market,period,side,quote_status,source_file,source_sha256
               from market_quotes where upper(sport)='NHL' and quote_status='OFFERED_PREGAME'"""
        ).fetchall()
        field_indexes = {
            "quote_id": 0, "event_id": 1, "game_key": 2, "quote_cohort_id": 3,
            "quote_captured_utc": 4, "market": 5, "period": 6, "side": 7,
            "quote_status": 8, "source_file": 9, "source_sha256": 10,
        }
        present = {
            field: sum(row[index] is not None and str(row[index]).strip() != "" for row in rows)
            for field, index in field_indexes.items()
        }
        markets = {}
        for row in rows:
            markets[row[5]] = markets.get(row[5], 0) + 1
        source_files = sorted({row[9] for row in rows})
        source_hashes = sorted({row[10] for row in rows})
        date_values = [row[4] for row in rows if row[4]]
        missing_schema_fields = {
            key: label for key, label in REQUIRED_PROVENANCE_FIELDS.items() if key not in columns
        }
        return {
            "audit": "NHL-SQLITE-QUOTE-PROVENANCE-AUDIT-2026-12-04",
            "database_sha256": sha256(database),
            "market_quotes_schema_columns": columns,
            "offered_pregame_rows": len(rows),
            "market_counts": markets,
            "quote_cohorts": len({row[3] for row in rows}),
            "distinct_events": len({row[1] for row in rows}),
            "distinct_games": len({row[2] for row in rows}),
            "quote_date_range": {"min": min(date_values) if date_values else None,
                                 "max": max(date_values) if date_values else None},
            "field_presence_counts": present,
            "source_files": source_files,
            "source_hashes": source_hashes,
            "missing_required_provenance_schema_fields": missing_schema_fields,
            "explicit_bookmaker_column_present": "bookmaker" in columns,
            "historical_target_seasons_present": False,
            "status": "CURRENT_SQLITE_QUOTES_PROVENANCE_PARTIAL; HISTORICAL_TARGET_BLOCKED",
            "production_authority_changed": False,
            "missing_data_policy": "MISSING_SOURCE_URL_OR_RAW_RESPONSE_OR_HISTORICAL_TARGET_REMAINS_BLOCKED",
        }
    finally:
        connection.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.database), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
