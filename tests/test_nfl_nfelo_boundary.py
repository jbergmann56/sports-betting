"""Synthetic tests for the research-only NFL nfelo boundary."""
import copy
import unittest

from research.nfl.nfelo_boundary import preflight_nfelo


SHA = "b" * 64


def row(**changes):
    value = {
        "benchmark_row_id": "nfelo-1",
        "game_id": "game-1",
        "quote_id": "quote-1",
        "market": "Spread",
        "side": "Home",
        "source_row_id": "source-1",
        "source": "nfelo",
        "benchmark_status": "PUBLISHED",
        "source_sha256": SHA,
        "kickoff_utc": "2026-11-19T01:00:00Z",
        "forecast_published_utc": "2026-11-18T16:00:00Z",
        "source_available_utc": "2026-11-18T16:05:00Z",
        "quoted_line": -3.5,
        "quoted_odds": -110,
    }
    value.update(changes)
    return value


class NfeloBoundaryTests(unittest.TestCase):
    def test_valid_source_row_is_not_a_performance_result(self):
        result = preflight_nfelo([row()], asof_utc="2026-11-18T18:00:00Z")
        self.assertTrue(result["preflight_passed"])
        self.assertFalse(result["paired_comparison_ready"])
        self.assertFalse(result["performance_computed"])
        self.assertFalse(result["production_authority"])

    def test_pairing_requires_internal_forecast_identity(self):
        result = preflight_nfelo([row(
            internal_forecast_id="internal-1",
            internal_release_id="NFL_REV2_CAL_20261024",
            internal_quote_id="quote-1",
        )], asof_utc="2026-11-18T18:00:00Z")
        self.assertTrue(result["paired_comparison_ready"])
        self.assertEqual(result["paired_internal_rows"], 1)

    def test_lookahead_and_future_evidence_fail_closed(self):
        result = preflight_nfelo([row(
            forecast_published_utc="2026-11-19T01:01:00Z",
            source_available_utc="2026-11-19T01:02:00Z",
        )], asof_utc="2026-11-18T18:00:00Z")
        self.assertFalse(result["preflight_passed"])
        self.assertIn("FORECAST_NOT_PREGAME", result["reason_counts"])
        self.assertIn("EVIDENCE_AFTER_AUDIT_CUTOFF", result["reason_counts"])

    def test_hash_status_and_duplicates_fail_closed(self):
        rows = [row(), row(benchmark_row_id="nfelo-1", source_sha256="bad")]
        original = copy.deepcopy(rows)
        result = preflight_nfelo(rows, asof_utc="2026-11-18T18:00:00Z")
        self.assertFalse(result["preflight_passed"])
        self.assertIn("DUPLICATE_BENCHMARK_ROW_ID", result["reason_counts"])
        self.assertIn("INVALID_SOURCE_HASH", result["reason_counts"])
        self.assertEqual(rows, original)

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            preflight_nfelo({}, asof_utc="2026-11-18T18:00:00Z")


if __name__ == "__main__":
    unittest.main()
