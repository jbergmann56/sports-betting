"""Synthetic tests for the research-only NFL uncertainty boundary."""
import copy
import unittest

from research.nfl.uncertainty_boundary import preflight_probability_uncertainty


SHA = "b" * 64


def row(**changes):
    value = {
        "observation_id": "uncertainty-1",
        "game_id": "game-1",
        "release_id": "NFL_REV2_CAL_20261024",
        "market": "Spread",
        "segment": "all",
        "uncertainty_method": "bootstrap_95",
        "calibration_sample_size": 200,
        "p_win": 0.45,
        "p_push": 0.05,
        "p_loss": 0.50,
        "p_win_lower": 0.40,
        "p_win_upper": 0.50,
        "p_push_lower": 0.02,
        "p_push_upper": 0.08,
        "p_loss_lower": 0.45,
        "p_loss_upper": 0.55,
        "forecast_source_sha256": SHA,
        "model_code_sha256": SHA,
        "feature_cutoff_utc": "2026-11-18T15:00:00Z",
        "forecast_time_utc": "2026-11-18T16:00:00Z",
        "outcome_observed_utc": "2026-11-19T04:00:00Z",
    }
    value.update(changes)
    return value


class ProbabilityUncertaintyBoundaryTests(unittest.TestCase):
    def test_valid_uncertainty_is_only_validated(self):
        result = preflight_probability_uncertainty(
            [row()], asof_utc="2026-11-18T18:00:00Z"
        )
        self.assertTrue(result["preflight_passed"])
        self.assertFalse(result["uncertainty_calibrated"])
        self.assertFalse(result["kelly_adjustment_computed"])
        self.assertFalse(result["probabilities_changed"])

    def test_invalid_probabilities_and_intervals_fail_closed(self):
        result = preflight_probability_uncertainty(
            [row(
                p_win=0.8,
                p_push=0.3,
                p_loss=-0.1,
                p_win_lower=0.9,
            )],
            asof_utc="2026-11-18T18:00:00Z",
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("INVALID_UNCONDITIONAL_PROBABILITIES", result["reason_counts"])
        self.assertIn("POINT_OUTSIDE_INTERVAL", result["reason_counts"])

    def test_sample_and_method_are_required(self):
        result = preflight_probability_uncertainty(
            [row(calibration_sample_size=0, uncertainty_method="")],
            asof_utc="2026-11-18T18:00:00Z",
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("INVALID_CALIBRATION_SAMPLE_SIZE", result["reason_counts"])
        self.assertIn("INVALID_UNCERTAINTY_METHOD", result["reason_counts"])

    def test_lookahead_and_hash_failures_do_not_mutate_input(self):
        rows = [row(
            feature_cutoff_utc="2026-11-18T17:00:00Z",
            outcome_observed_utc="2026-11-18T15:59:00Z",
            forecast_source_sha256="bad",
        )]
        original = copy.deepcopy(rows)
        result = preflight_probability_uncertainty(
            rows, asof_utc="2026-11-18T18:00:00Z"
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("FEATURE_AFTER_FORECAST", result["reason_counts"])
        self.assertIn("OUTCOME_NOT_AFTER_FORECAST", result["reason_counts"])
        self.assertIn("INVALID_FORECAST_SOURCE_SHA256", result["reason_counts"])
        self.assertEqual(rows, original)

    def test_duplicate_rows_and_invalid_input_are_rejected(self):
        with self.assertRaises(ValueError):
            preflight_probability_uncertainty({}, asof_utc="2026-11-18T18:00:00Z")
        result = preflight_probability_uncertainty(
            [row(), row(observation_id="uncertainty-1")],
            asof_utc="2026-11-18T18:00:00Z",
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("DUPLICATE_OBSERVATION_ID", result["reason_counts"])


if __name__ == "__main__":
    unittest.main()
