#!/usr/bin/env python3
"""Tests for the current-main Grand Salami/V15 evidence boundary."""

from __future__ import annotations

import copy
import importlib.util
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULT = ROOT / "docs/research/results/2026-12-21-nhl-gs-main-boundary.json"
SPEC = importlib.util.spec_from_file_location(
    "nhl_gs_main_boundary_20261221", HERE / "nhl_gs_main_boundary_20261221.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class MainBoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = json.loads(RESULT.read_text())

    def test_committed_manifest_is_fail_closed(self) -> None:
        summary = MODULE.audit(self.payload)
        self.assertEqual(summary["candidate_count"], 25)
        self.assertEqual(summary["unsupported_positive_claims"], 0)

    def test_positive_ledger_claim_is_rejected(self) -> None:
        bad = copy.deepcopy(self.payload)
        bad["boundary"]["exact_issued_v15_ledger_available"] = True
        with self.assertRaisesRegex(ValueError, "unsupported positive"):
            MODULE.audit(bad)

    def test_duplicate_candidate_is_rejected(self) -> None:
        bad = copy.deepcopy(self.payload)
        bad["candidates"].append(copy.deepcopy(bad["candidates"][0]))
        bad["source"]["filename_candidate_count"] += 1
        with self.assertRaisesRegex(ValueError, "duplicate"):
            MODULE.audit(bad)

    def test_unverified_receipt_state_is_rejected(self) -> None:
        bad = copy.deepcopy(self.payload)
        for row in bad["key_inspections"]:
            if row["path"].endswith("10d7b9cc.json"):
                row["workflow_state"] = "COMPLETE"
        with self.assertRaisesRegex(ValueError, "fail-closed"):
            MODULE.audit(bad)


if __name__ == "__main__":
    unittest.main()
