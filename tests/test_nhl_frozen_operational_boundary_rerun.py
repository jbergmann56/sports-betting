import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs" / "research" / "reproduction" / "nhl-2026-12-04" / "frozen_operational_boundary_rerun_20261204.json"


class TestNHLFrozenOperationalBoundaryRerun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(AUDIT.read_text(encoding="utf-8"))

    def test_current_boundary_counts_are_hash_pinned(self):
        self.assertEqual(self.payload["database_sha256"], "55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577")
        self.assertEqual(self.payload["score_rows"], 558)
        self.assertEqual(self.payload["quote_linked_rows"], 494)
        self.assertEqual(self.payload["action_status_counts"], {"PASS": 441, "RESEARCH_POSITIVE_EV": 21, "UNSCORED": 96})

    def test_frozen_first_and_authorization_boundaries_hold(self):
        self.assertIn("BEFORE_ANY_HISTORICAL_DISCOVERY", self.payload["frozen_first_rule"])
        self.assertEqual(self.payload["production_authorized_rows"], 0)
        self.assertFalse(self.payload["production_authority_changed"])
        self.assertIn("HISTORICAL_V0_1_REGISTRY_UNAVAILABLE", self.payload["replay_status"])


if __name__ == "__main__":
    unittest.main()
