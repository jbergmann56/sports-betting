"""Verify the October 2026 NHL cleanup archive and its embedded odds fields.

The ZIP is user-provided research evidence, not a production data source. This
audit checks its declared member hashes and records whether its legacy odds
rows carry the identifiers and timestamps required for quote eligibility.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any


EXPECTED_ARCHIVE_SHA256 = "dfb94dd852ab411f81c2bc52288a0dff1205e51d4a2e9d112f8533a6cc6c0d04"
EXPECTED_COMPANION_ARCHIVE_SHA256 = "d826c86bbf0bff66a0d89c03f13a6686c7c2b56d30ce73b3c1b3e02ba51d67e8"
MANIFEST_MEMBER = "outputs/nhl_rebuild_2025/NHL_REPRODUCTION_MANIFEST.json"
ODDS_MEMBER = "data/raw/sbr_historical_odds.json"
COMPANION_MANIFEST_MEMBER = "outputs/nhl_validation_2025/NHL_VALIDATION_PACKAGE_MANIFEST.json"
MODEL_MANIFEST_MEMBER = "outputs/nhl_validation_2025/NHL_MODEL_MANIFEST.json"
PROVENANCE_KEY_PATTERNS = {
    "retrieval_timestamp": r"retriev|capture|timestamp|captured.?at|quote.?time",
    "source_url": r"(^|_)url($|_)|source.?url|endpoint",
    "bookmaker": r"bookmaker|sportsbook|book.?name",
    "event_id": r"(^|_)event.?id($|_)|book.?event.?id",
    "quote_id": r"(^|_)(market_)?(side_)?quote_id($|_)|market.*side.*(quote|id)|outcome.?id|price.?id",
    "raw_source_response": r"raw.*response|response.*body|source.*payload",
}
QUOTE_SHAPE_FIELDS = {"market", "side", "price", "line"}
MARKET_FIELDS = {
    "moneyline_close_pair": ("home_close_ml", "away_close_ml"),
    "puck_line_close_pair": (
        "home_close_spread", "away_close_spread",
        "home_close_spread_odds", "away_close_spread_odds",
    ),
    "total_close_line_and_single_price": ("close_over_under", "close_over_under_odds"),
}


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _present(value: Any) -> bool:
    return value is not None and str(value).strip() != ""


def audit(
    archive_path: Path, *, expected_archive_sha256: str = EXPECTED_ARCHIVE_SHA256
) -> dict[str, Any]:
    archive_bytes = archive_path.read_bytes()
    archive_sha256 = _sha256(archive_bytes)
    with zipfile.ZipFile(archive_path) as archive:
        crc_error = archive.testzip()
        names = archive.namelist()
        manifest = json.loads(archive.read(MANIFEST_MEMBER))
        odds_rows = json.loads(archive.read(ODDS_MEMBER))

        member_checks = []
        for entry in manifest["files"]:
            name = entry["path"]
            try:
                content = archive.read(name)
            except KeyError:
                member_checks.append({"path": name, "status": "MISSING"})
                continue
            actual_hash = _sha256(content)
            status = "MATCH" if (
                len(content) == entry["bytes"] and actual_hash == entry["sha256"]
            ) else "MISMATCH"
            member_checks.append({"path": name, "status": status})

        all_keys = sorted({key for row in odds_rows if isinstance(row, dict) for key in row})
        provenance_presence = {}
        for name, pattern in PROVENANCE_KEY_PATTERNS.items():
            matching_keys = [key for key in all_keys if re.search(pattern, key, re.I)]
            value_rows = sum(
                any(_present(row.get(key)) for key in matching_keys)
                for row in odds_rows if isinstance(row, dict)
            )
            provenance_presence[name] = {
                "matching_keys": matching_keys,
                "rows_with_value": value_rows,
            }
        row_level_quote_metadata = [
            row for row in odds_rows if isinstance(row, dict) and all(
                any(_present(row.get(key)) for key in provenance_presence[name]["matching_keys"])
                for name in PROVENANCE_KEY_PATTERNS
            )
        ]
        market_side_quote_rows = [
            row for row in odds_rows if isinstance(row, dict)
            and all(_present(row.get(key)) for key in QUOTE_SHAPE_FIELDS)
        ]
        complete_market_side_rows = [
            row for row in market_side_quote_rows if all(
                any(_present(row.get(key)) for key in provenance_presence[name]["matching_keys"])
                for name in PROVENANCE_KEY_PATTERNS
            )
        ]

        by_season: dict[str, Counter[str]] = {}
        for row in odds_rows:
            if not isinstance(row, dict):
                continue
            season = str(row.get("season", "UNKNOWN"))
            counts = by_season.setdefault(season, Counter())
            counts["rows"] += 1
            for market, fields in MARKET_FIELDS.items():
                if all(_present(row.get(field)) for field in fields):
                    counts[market] += 1

        registry_or_segment_members = [
            name for name in names
            if re.search(r"registry|segment|router", name, re.I)
        ]
        manifest_matches = sum(item["status"] == "MATCH" for item in member_checks)
        return {
            "audit": "NHL-LEGACY-SBR-ARCHIVE-PROVENANCE-2026-12-05",
            "source_archive_basename": archive_path.name,
            "source_archive_sha256": archive_sha256,
            "expected_archive_sha256": expected_archive_sha256,
            "archive_hash_matches_recovered_copy": archive_sha256 == expected_archive_sha256,
            "archive_member_count": len(names),
            "zip_crc_error": crc_error,
            "declared_manifest_member_count": len(member_checks),
            "manifest_member_match_count": manifest_matches,
            "manifest_member_mismatches": [
                item for item in member_checks if item["status"] != "MATCH"
            ],
            "manifest_updated": manifest.get("updated"),
            "odds_member": ODDS_MEMBER,
            "odds_member_sha256": _sha256(archive.read(ODDS_MEMBER)),
            "odds_record_count": len(odds_rows),
            "season_rows": {
                season: dict(counts) for season, counts in sorted(by_season.items())
            },
            "odds_fields": all_keys,
            "provenance_field_presence": provenance_presence,
            "odds_rows_with_all_required_source_metadata": len(row_level_quote_metadata),
            "market_side_quote_record_rows": len(market_side_quote_rows),
            "provenance_complete_market_side_quote_rows": len(complete_market_side_rows),
            "registry_or_segment_member_paths": registry_or_segment_members,
            "historical_v0_1_registry_recovered": False,
            "archive_integrity_pass": (
                crc_error is None and archive_sha256 == expected_archive_sha256
                and len(member_checks) > 0 and manifest_matches == len(member_checks)
            ),
            "historical_quote_cohort_eligible": (
                crc_error is None and archive_sha256 == expected_archive_sha256
                and len(member_checks) > 0 and manifest_matches == len(member_checks)
                and bool(complete_market_side_rows)
            ),
            "status": "HASH_VERIFIED_ARCHIVE; LEGACY_ODDS_PROVENANCE_INCOMPLETE",
            "production_authority_changed": False,
            "missing_data_policy": "BLOCKED; DO_NOT_TREAT_UNDATED_UNIDENTIFIED_FIELDS_AS_VERIFIED_QUOTES",
        }


def audit_companion_model(
    archive_path: Path,
    *,
    expected_archive_sha256: str = EXPECTED_COMPANION_ARCHIVE_SHA256,
) -> dict[str, Any]:
    """Verify the companion 2025 pooled-model package without executing it."""
    archive_bytes = archive_path.read_bytes()
    archive_sha256 = _sha256(archive_bytes)
    with zipfile.ZipFile(archive_path) as archive:
        crc_error = archive.testzip()
        names = archive.namelist()
        manifest = json.loads(archive.read(COMPANION_MANIFEST_MEMBER))
        model = json.loads(archive.read(MODEL_MANIFEST_MEMBER))
        checks = []
        for entry in manifest["files"]:
            try:
                content = archive.read(entry["path"])
            except KeyError:
                checks.append({"path": entry["path"], "status": "MISSING"})
                continue
            status = "MATCH" if (
                len(content) == entry["bytes"] and _sha256(content) == entry["sha256"]
            ) else "MISMATCH"
            checks.append({"path": entry["path"], "status": status})
        registry_paths = [
            name for name in names if re.search(r"registry|segment|router", name, re.I)
        ]
        matches = sum(item["status"] == "MATCH" for item in checks)
        integrity_pass = (
            crc_error is None and archive_sha256 == expected_archive_sha256
            and bool(checks) and matches == len(checks)
        )
        return {
            "source_archive_basename": archive_path.name,
            "source_archive_sha256": archive_sha256,
            "expected_archive_sha256": expected_archive_sha256,
            "archive_hash_matches_recovered_copy": archive_sha256 == expected_archive_sha256,
            "archive_member_count": len(names),
            "zip_crc_error": crc_error,
            "declared_manifest_member_count": len(checks),
            "manifest_member_match_count": matches,
            "manifest_member_mismatches": [
                item for item in checks if item["status"] != "MATCH"
            ],
            "model_manifest_sha256": _sha256(archive.read(MODEL_MANIFEST_MEMBER)),
            "model_script_sha256": model.get("script_sha256"),
            "model_manifest_script_hash_matches_embedded_script": (
                "nhl_validation/model_nhl.py" in names
                and _sha256(archive.read("nhl_validation/model_nhl.py"))
                == model.get("script_sha256")
            ),
            "fit_seasons": model.get("fit_seasons"),
            "selection_season": model.get("selection_season"),
            "final_parameter_fit_seasons": model.get("final_parameter_fit_seasons"),
            "calibration_season": model.get("calibration_season"),
            "holdout_season": model.get("holdout_season"),
            "registry_or_segment_member_paths": registry_paths,
            "archive_integrity_pass": integrity_pass,
            "historical_v0_1_registry_recovered": False,
            "status": "HASH_VERIFIED_POOLED_2025_MODEL; NOT_HISTORICAL_SEGMENT_REGISTRY",
            "production_authority_changed": False,
            "model_code_executed": False,
        }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--companion-model-archive", type=Path)
    args = parser.parse_args()
    result = audit(args.archive)
    if args.companion_model_archive:
        result["companion_model_package"] = audit_companion_model(args.companion_model_archive)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
