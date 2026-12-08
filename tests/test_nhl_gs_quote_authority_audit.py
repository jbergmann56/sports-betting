"""Offline tests for Grand Salami quote-authority boundary."""

import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/gs_quote_authority_audit.py")
spec = importlib.util.spec_from_file_location("nhl_gs_quote_authority_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLGSQuoteAuthorityAudit(unittest.TestCase):
    def test_user_pasted_gs_rows_remain_research_only(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "spec.json").write_text(json.dumps({
                "quote_status": "USER_PASTED_UNAUTHENTICATED",
                "source": "User-pasted lines; timestamp unknown",
                "game_ids": ["1"], "contracts": [{"market": "GS Total"}],
            }), encoding="utf-8")
            (root / "audit.json").write_text(json.dumps({"original_totals_cdf": "NOT_CERTIFIED"}), encoding="utf-8")
            with (root / "ledger.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["model", "market", "quote_status", "authorized_stake_usd", "adjusted_kelly"])
                writer.writeheader(); writer.writerow({"model": "GS Day-0", "market": "GS Total", "quote_status": "USER_PASTED_UNAUTHENTICATED", "authorized_stake_usd": "0", "adjusted_kelly": ""})
            result = audit.audit(root / "spec.json", root / "audit.json", root / "ledger.csv")
            self.assertEqual(result["disposition"], "USER_PASTED_RESEARCH_ONLY; GS_V13_V14_QUOTE_GATE_OPEN")
            self.assertTrue(result["provenance"]["all_ledger_stakes_zero"])
            self.assertEqual(result["provenance"]["adjusted_kelly_populated"], 0)
            self.assertFalse(result["production_authority_changed"])

    def test_nonzero_stake_is_detected(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "spec.json").write_text(json.dumps({"game_ids": [], "contracts": []}), encoding="utf-8")
            (root / "audit.json").write_text(json.dumps({}), encoding="utf-8")
            with (root / "ledger.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["model", "market", "quote_status", "authorized_stake_usd", "adjusted_kelly"])
                writer.writeheader(); writer.writerow({"model": "x", "market": "GS ML", "quote_status": "x", "authorized_stake_usd": "1", "adjusted_kelly": "0.2"})
            result = audit.audit(root / "spec.json", root / "audit.json", root / "ledger.csv")
            self.assertFalse(result["provenance"]["all_ledger_stakes_zero"])
            self.assertEqual(result["provenance"]["adjusted_kelly_populated"], 1)


if __name__ == "__main__":
    unittest.main()
