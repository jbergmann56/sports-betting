"""Detect external-baseline capture, receipt and row-source hash variants."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture(path: Path) -> dict[str, object]:
    data = load(path)
    forecasts = data.get("forecasts", [])
    return {
        "path": str(path),
        "sha256": sha256(path),
        "provider": data.get("provider"),
        "slate_date": data.get("slate_date"),
        "published_utc": data.get("published_utc"),
        "source_url": data.get("source_url"),
        "source_kind": data.get("source_kind"),
        "forecast_rows": len(forecasts),
        "unique_games": len({(x.get("away"), x.get("home")) for x in forecasts}),
    }


def audit(primary: Path, receipt_sha256: str, refresh: list[Path] | None = None,
          row_source_hashes: list[str] | None = None) -> dict[str, object]:
    primary_record = capture(primary)
    refresh_records = [capture(path) for path in (refresh or [])]
    row_hashes = sorted(set(row_source_hashes or []))
    receipt_matches = primary_record["sha256"] == receipt_sha256.lower()
    row_matches = bool(row_hashes) and row_hashes == [primary_record["sha256"]]
    return {
        "audit": "NHL-EXTERNAL-BASELINE-PROVENANCE-AUDIT-2026-12-04",
        "primary_capture": primary_record,
        "receipt_sha256": receipt_sha256.lower(),
        "receipt_hash_matches_primary_capture": receipt_matches,
        "refresh_captures": refresh_records,
        "row_level_source_hashes": row_hashes,
        "row_level_hashes_match_primary_capture": row_matches,
        "provenance_consistent": receipt_matches and row_matches and not refresh_records,
        "disposition": ("RESEARCH_ONLY_PROVENANCE_VARIANT; NO_PROMOTION"
                         if not (receipt_matches and row_matches and not refresh_records)
                         else "RESEARCH_ONLY_EXTERNAL_BASELINE; NO_PROMOTION"),
        "production_authority_changed": False,
        "missing_data_policy": "HASH_VARIANTS_OR_UNAUTHENTICATED_EXTERNAL_FIELDS_REMAIN_RESEARCH_ONLY",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--primary", type=Path, required=True)
    parser.add_argument("--receipt-sha256", required=True)
    parser.add_argument("--refresh", type=Path, action="append")
    parser.add_argument("--row-source-hash", action="append")
    args = parser.parse_args()
    print(json.dumps(audit(args.primary, args.receipt_sha256, args.refresh, args.row_source_hash), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
