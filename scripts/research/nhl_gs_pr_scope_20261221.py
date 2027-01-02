#!/usr/bin/env python3
"""Validate the PR #94 Grand Salami research-only path boundary."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SCHEMA = "nhl_gs_pr_scope_v1"
ALLOWED_PREFIXES = ("docs/research/", "scripts/research/")
PROHIBITED_EXACT = {"ROADMAP.md"}
PROHIBITED_PREFIXES = (
    "gambling/",
    "app/",
    "tests/",
    "legacy_models/",
    ".github/",
)


def audit(payload: dict) -> dict:
    if payload.get("schema") != SCHEMA:
        raise ValueError("unexpected schema")
    paths = payload.get("changed_paths", [])
    if payload.get("population", {}).get("changed_files") != len(paths):
        raise ValueError("changed-file count mismatch")
    if len(paths) != len(set(paths)):
        raise ValueError("duplicate changed path")
    disallowed = [
        path for path in paths
        if path in PROHIBITED_EXACT
        or path.startswith(PROHIBITED_PREFIXES)
        or not path.startswith(ALLOWED_PREFIXES)
    ]
    if disallowed:
        raise ValueError(f"disallowed path: {disallowed[0]}")
    declared = payload.get("findings", {})
    expected_zero = (
        "runtime_paths",
        "application_paths",
        "test_suite_paths",
        "roadmap_paths",
        "frozen_v11_paths",
        "operational_store_paths",
    )
    if any(declared.get(key) != 0 for key in expected_zero):
        raise ValueError("non-zero prohibited classification")
    if declared.get("allowed_research_paths") != len(paths):
        raise ValueError("allowed path count mismatch")
    if payload.get("decision") != "PR94_RESEARCH_PATH_BOUNDARY_VERIFIED":
        raise ValueError("unexpected decision")
    return {
        "changed_files": len(paths),
        "allowed_research_paths": len(paths),
        "disallowed_paths": 0,
        "decision": payload["decision"],
    }


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {Path(sys.argv[0]).name} RESULT.json")
    result = audit(json.loads(Path(sys.argv[1]).read_text()))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
