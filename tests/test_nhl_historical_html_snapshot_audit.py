"""Offline tests for rendered historical NHL HTML evidence."""

import importlib.util
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/historical_html_snapshot_audit.py")
spec = importlib.util.spec_from_file_location("nhl_historical_html_snapshot_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLHistoricalHtmlSnapshotAudit(unittest.TestCase):
    def test_rendered_markets_remain_blocked_without_quote_provenance(self):
        html = """<!doctype html>
        <!-- saved from url=(0039)https://www.bovada.lv/sports/hockey/nhl -->
        <sp-multi-market-header><span>Spread</span></sp-multi-market-header>
        <sp-multi-market-header><span>Win</span></sp-multi-market-header>
        <sp-multi-market-header><span>Total</span></sp-multi-market-header>
        <a href="https://www.bovada.lv/sports/hockey/nhl/a-b-202303111307"></a>
        <a href="https://www.bovada.lv/sports/hockey/nhl/c-d-202303111537"></a>
        <span class="bet-price"> (-110) </span><span class="bet-price"> (+105) </span>
        """
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "snapshot.html"
            path.write_text(html, encoding="utf-8")
            result = audit.audit(path)
            self.assertEqual(result["event_count"], 2)
            self.assertEqual(result["market_families"], ["Spread", "Total", "Win"])
            self.assertEqual(result["rendered_price_spans"], 2)
            self.assertFalse(result["market_side_quote_id_present"])
            self.assertFalse(result["retrieval_timestamp_present"])
            self.assertEqual(
                result["provenance_status"],
                "RESEARCH_ONLY_BLOCKED_MISSING_RETRIEVAL_TIME_OR_MARKET_SIDE_QUOTE_ID",
            )
            self.assertFalse(result["production_authority_changed"])

    def test_explicit_quote_and_retrieval_attributes_can_be_detected(self):
        html = (
            '<a href="https://www.bovada.lv/sports/hockey/nhl/a-b-202303111307"></a>'
            '<span data-market-side-quote-id="q1" data-retrieval-timestamp="2023-03-11T12:00:00Z">'
            '<span class="bet-price"> (-110) </span></span>'
        )
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "snapshot.html"
            path.write_text(html, encoding="utf-8")
            result = audit.audit(path)
            self.assertTrue(result["market_side_quote_id_present"])
            self.assertTrue(result["retrieval_timestamp_present"])
            self.assertEqual(result["provenance_status"], "PROVENANCE_COMPLETE_CANDIDATE")

    def test_identical_copies_collapse_to_one_snapshot(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            left = root / "copy-a.html"
            right = root / "copy-b.html"
            left.write_bytes(b"same rendered snapshot")
            right.write_bytes(b"same rendered snapshot")
            result = audit.compare_snapshots(left, right)
            self.assertTrue(result["content_identical"])
            self.assertFalse(result["independent_sample_eligible"])
            self.assertEqual(
                result["sample_counting_rule"],
                "COLLAPSE_IDENTICAL_CONTENT_TO_ONE_SNAPSHOT",
            )

    def test_different_copies_still_need_provenance(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            left = root / "copy-a.html"
            right = root / "copy-b.html"
            left.write_bytes(b"snapshot one")
            right.write_bytes(b"snapshot two")
            result = audit.compare_snapshots(left, right)
            self.assertFalse(result["content_identical"])
            self.assertFalse(result["independent_sample_eligible"])
            self.assertIn("SEPARATE_RETRIEVAL", result["sample_counting_rule"])


if __name__ == "__main__":
    unittest.main()
