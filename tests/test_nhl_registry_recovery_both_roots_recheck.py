"""Regression checks for the fresh two-root frozen registry recheck."""

import json
import unittest
from pathlib import Path


ARTIFACT = (Path(__file__).resolve().parents[1] /
            "docs/research/reproduction/nhl-2026-12-04/"
            "registry_recovery_both_roots_recheck_20261205.json")


class TestNHLRegistryRecoveryBothRootsRecheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(ARTIFACT.read_text(encoding="utf-8"))

    def test_both_roots_and_missing_payload_are_pinned(self):
        self.assertEqual(len(self.data["roots"]), 2)
        self.assertFalse(self.data["payload_recovered"])
        self.assertEqual(self.data["exact_payload_files"], [])
        self.assertEqual(self.data["reference_only_files_count"], 9)

    def test_missing_evidence_keeps_gate_blocked(self):
        self.assertIn("exact frozen v0.1 registry payload", self.data["missing_evidence"])
        self.assertEqual(self.data["missing_data_policy"],
                         "BLOCKED; mentions and later registries cannot substitute payload")
        self.assertFalse(self.data["production_authority_changed"])


if __name__ == "__main__":
    unittest.main()
