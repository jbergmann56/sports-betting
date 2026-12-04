"""Regression checks for the pinned external-baseline finality recheck."""

import json
import unittest
from pathlib import Path


ARTIFACT = (Path(__file__).resolve().parents[1] /
            "docs/research/reproduction/nhl-2026-12-04/"
            "external_baseline_finality_recheck_20261204.json")


class TestNHLExternalBaselineFinalityRecheck(unittest.TestCase):
    def test_recheck_keeps_outcome_scoring_blocked(self):
        record = json.loads(ARTIFACT.read_text(encoding="utf-8"))
        self.assertEqual(record["fresh_request"]["status"], "NETWORK_UNAVAILABLE_DNS")
        snapshot = record["saved_snapshot"]
        self.assertEqual(snapshot["games"], 12)
        self.assertEqual(snapshot["final_games"], 0)
        self.assertFalse(snapshot["eligible_for_outcome_evaluation"])
        self.assertFalse(record["production_authority_changed"])
        self.assertIn("BLOCKED", record["disposition"])


if __name__ == "__main__":
    unittest.main()
