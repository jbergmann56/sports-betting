"""Offline tests for V15 observed/proxy market coverage separation."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/v15_market_coverage_audit.py")
spec = importlib.util.spec_from_file_location("nhl_v15_market_coverage_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLV15MarketCoverageAudit(unittest.TestCase):
    def test_proxy_rows_are_never_quote_eligible(self):
        manifest = {
            "synthetic_market_coverage": {
                "2022": {"OBSERVED_ARCHIVED": 12, "RETROSPECTIVE_DAY0_PROXY": 3},
                "2023": {"OBSERVED_ARCHIVED": 4, "RETROSPECTIVE_DAY0_PROXY": 8},
            },
            "caveats": [
                "retrospective synthetic totals quotes are not genuine market tests",
            ],
        }
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "manifest.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            result = audit.audit(path)
            self.assertEqual(result["observed_archived_rows"], 16)
            self.assertEqual(result["retrospective_day0_proxy_rows"], 11)
            self.assertEqual(result["proxy_quote_eligible_rows"], 0)
            self.assertEqual(result["status"], "RESEARCH_ONLY_PROXY_COVERAGE_BLOCKED")
            self.assertEqual(
                result["quote_policy"],
                "BLOCK_RETROSPECTIVE_PROXY_ROWS_FROM_QUOTE_COHORT",
            )
            self.assertFalse(result["production_authority_changed"])

    def test_missing_caveat_keeps_coverage_blocked(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "manifest.json"
            path.write_text(json.dumps({
                "synthetic_market_coverage": {
                    "2025": {"OBSERVED_ARCHIVED": 1, "RETROSPECTIVE_DAY0_PROXY": 2},
                },
                "caveats": [],
            }), encoding="utf-8")
            result = audit.audit(path)
            self.assertEqual(result["status"], "BLOCKED_MISSING_SYNTHETIC_MARKET_CAVEAT")
            self.assertEqual(result["proxy_quote_eligible_rows"], 0)


if __name__ == "__main__":
    unittest.main()
