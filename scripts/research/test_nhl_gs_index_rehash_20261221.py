#!/usr/bin/env python3
"""Tests for the GS source-index byte-rehash classification."""

from __future__ import annotations

import copy
import importlib.util
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULT = ROOT / "docs/research/results/2026-12-21-nhl-gs-index-rehash.json"
SPEC = importlib.util.spec_from_file_location(
    "nhl_gs_index_rehash_20261221", HERE / "nhl_gs_index_rehash_20261221.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class IndexRehashTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = json.loads(RESULT.read_text())

    def test_current_manifest_passes(self) -> None:
        result = MODULE.audit(self.payload)
        self.assertEqual(result["current_digest_matches"], 47)
        self.assertEqual(result["unresolved_current_mismatches"], 0)

    def test_missing_path_is_rejected(self) -> None:
        bad = copy.deepcopy(self.payload)
        bad["counts"]["missing_paths"] = 1
        bad["counts"]["current_digest_matches"] = 46
        with self.assertRaisesRegex(ValueError, "counts"):
            MODULE.audit(bad)

    def test_latest_digest_mismatch_is_rejected(self) -> None:
        bad = copy.deepcopy(self.payload)
        bad["versioned_paths"][0]["latest_indexed_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "latest checkpoint"):
            MODULE.audit(bad)

    def test_collapsed_history_is_rejected(self) -> None:
        bad = copy.deepcopy(self.payload)
        row = bad["versioned_paths"][0]
        row["historical_indexed_sha256"] = row["actual_current_sha256"]
        with self.assertRaisesRegex(ValueError, "collapsed"):
            MODULE.audit(bad)


if __name__ == "__main__":
    unittest.main()
