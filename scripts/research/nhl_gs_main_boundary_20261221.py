#!/usr/bin/env python3
"""Validate a fail-closed current-main Grand Salami/V15 evidence boundary."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

SCHEMA = "nhl_gs_main_boundary_v1"
GIT_SHA = re.compile(r"^[0-9a-f]{40}$")
ALLOWED_CATEGORIES = {
    "research_decision",
    "implementation_receipt",
    "research_index",
    "research_plan",
    "research_code",
    "recovery_document",
    "runtime_capture_code",
    "research_clone_code",
    "synthetic_or_validation_test",
}
KEY_PATHS = {
    "gambling/models/nhl/gs_v15_matched.py",
    "docs/sports/nhl-grand-salami-recovery.md",
    "tests/test_nhl_gs_omitted_spread.py",
    "docs/research/implementations/receipts/2026-12-07-NHL-NHL_V15_CONDITIONAL_COUNT-10d7b9cc.json",
}


def audit(payload: dict) -> dict:
    """Return audit counts, rejecting any unsupported positive evidence claim."""
    if payload.get("schema") != SCHEMA:
        raise ValueError("unexpected schema")
    source = payload.get("source", {})
    if not GIT_SHA.fullmatch(source.get("main_head", "")):
        raise ValueError("invalid main head")
    candidates = payload.get("candidates", [])
    if source.get("filename_candidate_count") != len(candidates):
        raise ValueError("candidate count mismatch")

    paths = [row.get("path") for row in candidates]
    if len(paths) != len(set(paths)):
        raise ValueError("duplicate candidate path")
    for row in candidates:
        if not GIT_SHA.fullmatch(row.get("blob_sha", "")):
            raise ValueError("invalid blob sha")
        if row.get("category") not in ALLOWED_CATEGORIES:
            raise ValueError("unknown category")

    boundary = payload.get("boundary", {})
    prohibited_positive = {
        "exact_issued_v15_ledger_available",
        "original_spread_checkpoint_receipt_available",
        "operational_modeldata_sync_receipt_with_readback",
    }
    if any(boundary.get(key) is not False for key in prohibited_positive):
        raise ValueError("unsupported positive evidence claim")

    inspections = {row.get("path"): row for row in payload.get("key_inspections", [])}
    if set(inspections) != KEY_PATHS:
        raise ValueError("key inspection coverage mismatch")
    if inspections["gambling/models/nhl/gs_v15_matched.py"].get("identity") != "prior-season clone; not frozen V15":
        raise ValueError("clone identity mismatch")
    receipt = inspections[
        "docs/research/implementations/receipts/2026-12-07-NHL-NHL_V15_CONDITIONAL_COUNT-10d7b9cc.json"
    ]
    if receipt.get("workflow_state") != "BLOCKED" or receipt.get("parity_status") != "NOT_RUN":
        raise ValueError("implementation receipt is not fail-closed")
    if inspections["tests/test_nhl_gs_omitted_spread.py"].get("fixture_type") != "synthetic":
        raise ValueError("spread fixture provenance mismatch")

    counts = Counter(row["category"] for row in candidates)
    declared = payload.get("classification_counts", {})
    if dict(sorted(counts.items())) != dict(sorted(declared.items())):
        raise ValueError("classification counts mismatch")
    return {
        "candidate_count": len(candidates),
        "classification_counts": dict(sorted(counts.items())),
        "unsupported_positive_claims": 0,
        "decision": payload.get("decision"),
    }


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {Path(sys.argv[0]).name} RESULT.json")
    payload = json.loads(Path(sys.argv[1]).read_text())
    print(json.dumps(audit(payload), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
