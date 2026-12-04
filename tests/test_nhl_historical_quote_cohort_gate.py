import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs" / "research" / "reproduction" / "nhl-2026-12-04" / "historical_quote_cohort_gate.json"


class TestNHLHistoricalQuoteCohortGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(AUDIT.read_text(encoding="utf-8"))

    def test_target_and_ml_gap_are_hash_pinned(self):
        self.assertEqual(self.payload["target_games"], 4198)
        self.assertEqual(self.payload["inputs"]["ML"]["direct_provenance_rows"], 4195)
        self.assertEqual(
            self.payload["inputs"]["ML"]["missing_game_ids"],
            ["2022020485", "2023020691", "2023021164"],
        )

    def test_pl_and_ou_market_gates_remain_ineligible(self):
        pl = self.payload["inputs"]["PL"]
        ou = self.payload["inputs"]["OU"]
        self.assertEqual(pl["price_rows"], 0)
        self.assertEqual(pl["quote_eligible_rows"], 0)
        self.assertEqual(ou["price_rows"], 59)
        self.assertEqual(ou["timing_unverified_price_rows"], 59)
        self.assertEqual(ou["quote_eligible_rows"], 0)

    def test_authority_and_synthesis_gates_are_false(self):
        self.assertFalse(self.payload["frozen_v0_1_registry_recovered"])
        self.assertFalse(self.payload["frozen_registry_replay_run"])
        self.assertFalse(self.payload["discovery_promotion_allowed"])
        self.assertFalse(self.payload["production_authority_changed"])


if __name__ == "__main__":
    unittest.main()
