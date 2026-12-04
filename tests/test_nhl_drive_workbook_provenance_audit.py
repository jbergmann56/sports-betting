"""Regression checks for the hash-pinned Drive workbook audit."""

import json
import unittest
from pathlib import Path


AUDIT = (Path(__file__).resolve().parents[1] /
         "docs/research/reproduction/nhl-2026-12-04/drive_workbook_provenance_audit.json")


class TestNHLDriveWorkbookProvenanceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(AUDIT.read_text(encoding="utf-8"))

    def test_no_rows_or_authority_changes(self):
        self.assertEqual(self.payload["rows_ingested"], 0)
        self.assertEqual(self.payload["quote_eligible_rows"], 0)
        self.assertFalse(self.payload["production_authority_changed"])

    def test_native_variants_are_provenance_blocked(self):
        variants = [item for item in self.payload["artifacts"]
                    if item["name"] != "NHL_DB_Gamble2.xlsx"]
        self.assertEqual(len(variants), 3)
        for item in variants:
            self.assertEqual(item["hidden_sheet_count"], 0)
            self.assertEqual(item["provenance_headers"], [])
            self.assertEqual(item["status"], "RESEARCH_ONLY_DERIVED_WORKBOOK_BLOCKED")

    def test_large_variant_is_not_nhl_evidence(self):
        item = next(item for item in self.payload["artifacts"]
                    if item["name"] == "NHL_DB_Gamble2.xlsx")
        self.assertEqual(item["status"], "WRONG_SPORT_NFL_BLOCKED")
        self.assertIn("NFL_Results", item["native_sheet_titles"])


if __name__ == "__main__":
    unittest.main()
