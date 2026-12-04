"""Synthetic tests for the research-only integer-spread push boundary."""
import copy
import unittest

from research.nfl.push_calibration_boundary import preflight_integer_spread_push


SHA = "d" * 64


def row(**changes):
    value = {
        "observation_id": "push-1",
        "game_id": "game-1",
        "quote_id": "quote-1",
        "release_id": "NFL_REV2_CAL_20261024",
        "market": "Spread",
        "side": "Home",
        "line": -3,
        "outcome": "PUSH",
        "push_evidence_verified": True,
        "quote_source_sha256": SHA,
        "outcome_source_sha256": SHA,
        "model_code_sha256": SHA,
        "feature_cutoff_utc": "2026-11-18T15:00:00Z",
        "forecast_time_utc": "2026-11-18T16:00:00Z",
        "outcome_observed_utc": "2026-11-19T04:00:00Z",
    }
    value.update(changes)
    return value


class IntegerSpreadPushBoundaryTests(unittest.TestCase):
    def test_valid_integer_push_is_only_validated(self):
        result = preflight_integer_spread_push(
            [row()], asof_utc="2026-11-18T18:00:00Z"
        )
        self.assertTrue(result["preflight_passed"])
        self.assertEqual(result["push_rows"], 1)
        self.assertFalse(result["push_calibration_computed"])
        self.assertFalse(result["probabilities_changed"])

    def test_half_point_or_unverified_push_fails_closed(self):
        result = preflight_integer_spread_push(
            [row(line=-3.5, push_evidence_verified=False)],
            asof_utc="2026-11-18T18:00:00Z",
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("NOT_INTEGER_SPREAD", result["reason_counts"])
        self.assertIn("PUSH_EVIDENCE_UNVERIFIED", result["reason_counts"])

    def test_lookahead_and_wrong_market_fail_closed(self):
        result = preflight_integer_spread_push(
            [row(
                market="Total",
                feature_cutoff_utc="2026-11-18T17:00:00Z",
                outcome_observed_utc="2026-11-18T15:59:00Z",
            )],
            asof_utc="2026-11-18T18:00:00Z",
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("NOT_SPREAD_MARKET", result["reason_counts"])
        self.assertIn("FEATURE_AFTER_FORECAST", result["reason_counts"])
        self.assertIn("OUTCOME_NOT_AFTER_FORECAST", result["reason_counts"])

    def test_duplicate_and_hash_failures_do_not_mutate_input(self):
        rows = [row(), row(observation_id="push-1", quote_source_sha256="bad")]
        original = copy.deepcopy(rows)
        result = preflight_integer_spread_push(
            rows, asof_utc="2026-11-18T18:00:00Z"
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("DUPLICATE_OBSERVATION_ID", result["reason_counts"])
        self.assertIn("INVALID_QUOTE_SOURCE_HASH", result["reason_counts"])
        self.assertEqual(rows, original)

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            preflight_integer_spread_push(
                {}, asof_utc="2026-11-18T18:00:00Z"
            )


if __name__ == "__main__":
    unittest.main()
