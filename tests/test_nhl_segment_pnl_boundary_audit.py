"""Offline tests for actual-cash versus paper P&L boundaries."""

import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/segment_pnl_boundary_audit.py")
spec = importlib.util.spec_from_file_location("nhl_segment_pnl_boundary_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


FIELDS = ["Bovada Ref", "Staked", "P&L", "Result", "Model evidence", "Settlement transaction ID"]


class TestNHLSegmentPnlBoundaryAudit(unittest.TestCase):
    def test_reconciled_cash_stays_separate_from_model_attribution(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            actual = root / "actual.csv"
            with actual.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerow({
                    "Bovada Ref": "ref-1", "Staked": "10.00", "P&L": "9.09",
                    "Result": "Win", "Model evidence": "PROXY_PAIRED_MARKET__NOT_VERIFIED",
                    "Settlement transaction ID": "tx-1",
                })
            receipt = root / "receipt.json"
            receipt.write_text(json.dumps({"tickets": 1, "stake_cents": 1000, "pnl_cents": 909}), encoding="utf-8")
            result = audit.audit(actual, receipt)
            self.assertTrue(result["cash_ledger_reconciles"])
            self.assertEqual(result["actual_proxy_or_unverified_evidence_rows"], 1)
            self.assertFalse(result["model_pnl_attribution_allowed"])
            self.assertEqual(result["disposition"], "CASH_LEDGER_RECONCILES_BUT_MODEL_ATTRIBUTION_BLOCKED")

    def test_paper_rows_have_no_cash_transaction_boundary(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            actual = root / "actual.csv"
            with actual.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerow({
                    "Bovada Ref": "ref-1", "Staked": "10.00", "P&L": "-10.00",
                    "Result": "Loss", "Model evidence": "VERIFIED_CASH_EVIDENCE",
                    "Settlement transaction ID": "tx-1",
                })
            receipt = root / "receipt.json"
            receipt.write_text(json.dumps({"tickets": 1, "stake_cents": 1000, "pnl_cents": -1000}), encoding="utf-8")
            paper = root / "paper.csv"
            with paper.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["Game", "P&L"])
                writer.writeheader(); writer.writerow({"Game": "A@B", "P&L": "1.0"})
            result = audit.audit(actual, receipt, paper)
            self.assertEqual(result["paper_rows"], 1)
            self.assertEqual(result["paper_transaction_id_rows"], 0)
            self.assertEqual(result["paper_disposition"], "HYPOTHETICAL_RESEARCH_ONLY")


if __name__ == "__main__":
    unittest.main()
