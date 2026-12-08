"""Synthetic tests for the research-only NFL moneyline tie boundary."""
import copy
import unittest

from research.nfl.moneyline_tie_boundary import preflight_moneyline_tie


SHA = "f" * 64


def row(**changes):
    value = {
        "observation_id": "moneyline-tie-1",
        "game_id": "game-1",
        "quote_id": "quote-1",
        "release_id": "NFL_REV2_CAL_20261024",
        "market": "Moneyline",
        "side": "Home",
        "outcome": "TIE",
        "tie_evidence_verified": True,
        "quote_source_sha256": SHA,
        "outcome_source_sha256": SHA,
        "model_code_sha256": SHA,
        "feature_cutoff_utc": "2026-11-18T15:00:00Z",
        "forecast_time_utc": "2026-11-18T16:00:00Z",
        "outcome_observed_utc": "2026-11-19T04:00:00Z",
    }
    value.update(changes)
    return value


class MoneylineTieBoundaryTests(unittest.TestCase):
    def test_valid_tie_is_only_validated(self):
        result = preflight_moneyline_tie(
            [row()], asof_utc="2026-11-18T18:00:00Z"
        )
        self.assertTrue(result["preflight_passed"])
        self.assertEqual(result["tie_rows"], 1)
        self.assertFalse(result["tie_calibration_computed"])
        self.assertFalse(result["probabilities_changed"])

    def test_unverified_tie_or_wrong_market_fails_closed(self):
        result = preflight_moneyline_tie(
            [row(tie_evidence_verified=False, market="Spread")],
            asof_utc="2026-11-18T18:00:00Z",
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("TIE_EVIDENCE_UNVERIFIED", result["reason_counts"])
        self.assertIn("NOT_MONEYLINE_MARKET", result["reason_counts"])

    def test_lookahead_and_invalid_outcome_fail_closed(self):
        result = preflight_moneyline_tie(
            [row(
                outcome="PUSH",
                feature_cutoff_utc="2026-11-18T17:00:00Z",
                outcome_observed_utc="2026-11-18T15:59:00Z",
            )],
            asof_utc="2026-11-18T18:00:00Z",
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("INVALID_OUTCOME", result["reason_counts"])
        self.assertIn("FEATURE_AFTER_FORECAST", result["reason_counts"])
        self.assertIn("OUTCOME_NOT_AFTER_FORECAST", result["reason_counts"])

    def test_duplicate_and_hash_failures_do_not_mutate_input(self):
        rows = [row(), row(observation_id="moneyline-tie-1", quote_source_sha256="bad")]
        original = copy.deepcopy(rows)
        result = preflight_moneyline_tie(
            rows, asof_utc="2026-11-18T18:00:00Z"
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("DUPLICATE_OBSERVATION_ID", result["reason_counts"])
        self.assertIn("INVALID_QUOTE_SOURCE_SHA256", result["reason_counts"])
        self.assertEqual(rows, original)

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            preflight_moneyline_tie({}, asof_utc="2026-11-18T18:00:00Z")


if __name__ == "__main__":
    unittest.main()
