import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs" / "research" / "reproduction" / "nhl-2026-12-04" / "puckapi_provenance_audit.json"


class TestNHLPuckApiProvenanceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(AUDIT.read_text(encoding="utf-8"))

    def test_documentation_is_pinned_to_official_sources(self):
        self.assertIn("https://puckapi.com/docs/get-odds", self.payload["source_urls"])
        self.assertIn("https://puckapi.com/docs/timing-and-rights", self.payload["source_urls"])
        self.assertEqual(self.payload["endpoint"], "get_odds")

    def test_provider_provenance_gaps_are_explicit(self):
        gaps = " ".join(self.payload["documented_provenance_gaps"])
        self.assertIn("source list", gaps)
        self.assertIn("revision history", gaps)
        self.assertIn("market-side quote ID", gaps)
        self.assertEqual(self.payload["status"], "RESEARCH_ONLY_PROVIDER_LEAD_BLOCKED")

    def test_no_rows_or_authority_changes(self):
        self.assertEqual(self.payload["rows_ingested"], 0)
        self.assertEqual(self.payload["quote_eligible_rows"], 0)
        self.assertFalse(self.payload["production_authority_changed"])
        self.assertFalse(self.payload["substitution_authorized"])


if __name__ == "__main__":
    unittest.main()
