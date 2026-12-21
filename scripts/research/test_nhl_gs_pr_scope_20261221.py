#!/usr/bin/env python3
"""Tests for the PR #94 research-only path boundary."""

from __future__ import annotations

import copy
import importlib.util
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULT = ROOT / "docs/research/results/2026-12-21-nhl-gs-pr-scope.json"
SPEC = importlib.util.spec_from_file_location(
    "nhl_gs_pr_scope_20261221", HERE / "nhl_gs_pr_scope_20261221.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class PrScopeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = json.loads(RESULT.read_text())

    def test_current_manifest_is_research_only(self) -> None:
        result = MODULE.audit(self.payload)
        self.assertEqual(result["changed_files"], 51)
        self.assertEqual(result["disallowed_paths"], 0)

    def test_runtime_path_is_rejected(self) -> None:
        bad = copy.deepcopy(self.payload)
        bad["changed_paths"].append("gambling/models/nhl/frozen_v11.py")
        bad["population"]["changed_files"] += 1
        with self.assertRaisesRegex(ValueError, "disallowed path"):
            MODULE.audit(bad)

    def test_roadmap_change_is_rejected(self) -> None:
        bad = copy.deepcopy(self.payload)
        bad["changed_paths"].append("ROADMAP.md")
        bad["population"]["changed_files"] += 1
        with self.assertRaisesRegex(ValueError, "disallowed path"):
            MODULE.audit(bad)

    def test_nonzero_prohibited_classification_is_rejected(self) -> None:
        bad = copy.deepcopy(self.payload)
        bad["findings"]["frozen_v11_paths"] = 1
        with self.assertRaisesRegex(ValueError, "non-zero prohibited"):
            MODULE.audit(bad)


if __name__ == "__main__":
    unittest.main()
