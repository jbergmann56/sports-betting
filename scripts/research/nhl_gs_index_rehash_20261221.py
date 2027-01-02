#!/usr/bin/env python3
"""Validate the version-aware result of a GS source-index byte rehash."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SCHEMA = "nhl_gs_index_rehash_v1"
SHA256 = re.compile(r"^[0-9a-f]{64}$")
VERSIONED_PATHS = {
    "scripts/research/nhl_gs_paired_cohort_audit_20261219.py",
    "scripts/research/test_nhl_gs_paired_cohort_audit_20261219.py",
}


def audit(payload: dict) -> dict:
    if payload.get("schema") != SCHEMA:
        raise ValueError("unexpected schema")
    counts = payload.get("counts", {})
    expected = {
        "reference_entries": 50,
        "unique_paths": 47,
        "current_digest_matches": 47,
        "missing_paths": 0,
        "unresolved_current_mismatches": 0,
        "versioned_paths": 2,
        "historical_digest_variants": 2,
    }
    if counts != expected:
        raise ValueError("unexpected rehash counts")
    rows = payload.get("versioned_paths", [])
    if {row.get("path") for row in rows} != VERSIONED_PATHS:
        raise ValueError("versioned path set mismatch")
    for row in rows:
        if not SHA256.fullmatch(row.get("actual_current_sha256", "")):
            raise ValueError("invalid current digest")
        if row.get("actual_current_sha256") != row.get("latest_indexed_sha256"):
            raise ValueError("current bytes do not match latest checkpoint")
        if not SHA256.fullmatch(row.get("historical_indexed_sha256", "")):
            raise ValueError("invalid historical digest")
        if row["historical_indexed_sha256"] == row["actual_current_sha256"]:
            raise ValueError("version history collapsed")
        if row.get("historical_checkpoint") != "gs_20261219_2300":
            raise ValueError("unexpected historical checkpoint")
        if row.get("latest_checkpoint") != "gs_20261220_0300":
            raise ValueError("unexpected latest checkpoint")
    if payload.get("decision") != "INDEX_REFERENCED_BYTES_VERIFIED_VERSIONED_HISTORY_PRESERVED":
        raise ValueError("unexpected decision")
    return {
        "unique_paths": 47,
        "current_digest_matches": 47,
        "unresolved_current_mismatches": 0,
        "versioned_paths": 2,
        "decision": payload["decision"],
    }


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {Path(sys.argv[0]).name} RESULT.json")
    print(json.dumps(audit(json.loads(Path(sys.argv[1]).read_text())), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
