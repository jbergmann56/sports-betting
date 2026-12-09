"""Synthetic tests for the research-only NFL calibration boundary."""
import copy
import unittest

from research.nfl.calibration_boundary import preflight_calibration


SHA = "c" * 64


def row(**changes):
    value = {
        "observation_id": "obs-1",
        "game_id": "game-1",
        "release_id": "NFL_REV2_CAL_20261024",
        "market": "Spread",
        "segment": "all",
        "outcome": "WIN",
        "forecast_source_sha256": SHA,
        "outcome_source_sha256": SHA,
        "model_code_sha256": SHA,
        "p_win": 0.45,
        "p_push": 0.05,
        "p_loss": 0.50,
        "train_through_utc": "2026-11-17T00:00:00Z",
        "feature_cutoff_utc": "2026-11-18T15:00:00Z",
        "forecast_time_utc": "2026-11-18T16:00:00Z",
        "outcome_observed_utc": "2026-11-19T04:00:00Z",
    }
    value.update(changes)
    return value


class CalibrationBoundaryTests(unittest.TestCase):
    def test_valid_row_is_only_validated(self):
        result = preflight_calibration(
            [row()], asof_utc="2026-11-18T18:00:00Z"
        )
        self.assertTrue(result["preflight_passed"])
        self.assertFalse(result["calibration_computed"])
        self.assertFalse(result["probabilities_changed"])
        self.assertFalse(result["production_authority"])

    def test_feature_training_and_outcome_lookahead_fail_closed(self):
        result = preflight_calibration([row(
            train_through_utc="2026-11-18T16:01:00Z",
            feature_cutoff_utc="2026-11-18T16:00:00Z",
            outcome_observed_utc="2026-11-18T15:59:00Z",
        )], asof_utc="2026-11-18T18:00:00Z")
        self.assertFalse(result["preflight_passed"])
        self.assertIn("TRAIN_AFTER_FEATURE_CUTOFF", result["reason_counts"])
        self.assertIn("OUTCOME_NOT_AFTER_FORECAST", result["reason_counts"])

    def test_probability_release_and_source_contract_fail_closed(self):
        result = preflight_calibration([row(
            release_id="unapproved",
            p_win=0.8,
            p_push=0.3,
            p_loss=-0.1,
            forecast_source_sha256="bad",
        )], asof_utc="2026-11-18T18:00:00Z")
        self.assertFalse(result["preflight_passed"])
        self.assertIn("UNREGISTERED_RELEASE", result["reason_counts"])
        self.assertIn("INVALID_UNCONDITIONAL_PROBABILITIES", result["reason_counts"])
        self.assertIn("INVALID_FORECAST_SOURCE_SHA256", result["reason_counts"])

    def test_duplicate_rows_do_not_mutate_input(self):
        rows = [row(), row(observation_id="obs-1", game_id="game-2")]
        original = copy.deepcopy(rows)
        result = preflight_calibration(rows, asof_utc="2026-11-18T18:00:00Z")
        self.assertFalse(result["preflight_passed"])
        self.assertIn("DUPLICATE_OBSERVATION_ID", result["reason_counts"])
        self.assertEqual(rows, original)

    def test_pregame_evidence_after_cutoff_is_rejected(self):
        result = preflight_calibration([row(
            forecast_time_utc="2026-11-18T18:01:00Z"
        )], asof_utc="2026-11-18T18:00:00Z")
        self.assertFalse(result["preflight_passed"])
        self.assertIn("PREGAME_EVIDENCE_AFTER_AUDIT_CUTOFF", result["reason_counts"])

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            preflight_calibration({}, asof_utc="2026-11-18T18:00:00Z")


if __name__ == "__main__":
    unittest.main()
