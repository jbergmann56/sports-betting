import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs" / "research" / "reproduction" / "nhl-2026-12-04" / "clean_rebuilt_workbook_provenance_audit.json"


class TestNHLCleanRebuiltWorkbookProvenanceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(AUDIT.read_text(encoding="utf-8"))

    def test_workbook_hash_and_scope_are_pinned(self):
        self.assertEqual(self.payload["artifact"], "NHL_DB_CLEAN_REBUILT_2025.xlsx")
        self.assertEqual(self.payload["sha256"], "bfbff62d7cd8ba4c2ca8082c39d1f826f64fa1eb9942a612480cdae6a44aa4fb")
        self.assertEqual(self.payload["rows"], 6551)

    def test_historical_market_counts_are_explicit(self):
        self.assertEqual(self.payload["by_season_end"]["2022"]["rows_with_any_ml"], 1395)
        self.assertEqual(self.payload["by_season_end"]["2023"]["rows_with_any_ml"], 301)
        self.assertEqual(self.payload["by_season_end"]["2024"]["rows_with_any_ml"], 0)
        self.assertEqual(self.payload["by_season_end"]["2025"]["rows_with_total_line"], 59)

    def test_target_crosswalk_does_not_promote_derived_rows(self):
        crosswalk = self.payload["target_slate_crosswalk"]
        self.assertEqual(crosswalk["market_rows_with_target_id"], 360)
        self.assertEqual(crosswalk["2022-23"]["target_ids_with_workbook_market"], 301)
        self.assertEqual(crosswalk["2023-24"]["target_ids_with_workbook_market"], 0)
        self.assertEqual(crosswalk["2024-25"]["target_ids_with_workbook_market"], 59)
        self.assertEqual(crosswalk["status"], "RESEARCH_ONLY_NO_PROVENANCE")

    def test_provenance_gate_blocks_derived_rows(self):
        self.assertEqual(self.payload["source_records"]["rows"], 2654)
        self.assertEqual(self.payload["source_records"]["provenance_headers"], [])
        self.assertIn("bookmaker", self.payload["required_provenance_fields_absent"])
        self.assertIn("quote_timestamp_utc", self.payload["required_provenance_fields_absent"])
        self.assertIn("market_side_quote_id", self.payload["required_provenance_fields_absent"])
        self.assertEqual(self.payload["quote_eligible_rows"], 0)
        self.assertEqual(self.payload["rows_ingested"], 0)
        self.assertFalse(self.payload["production_authority_changed"])


if __name__ == "__main__":
    unittest.main()
