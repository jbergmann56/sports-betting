"""Synthetic tests for the research-only NFL joint target boundary."""
import copy
import unittest

from research.nfl.joint_distribution_boundary import preflight_joint_target_vectors


SHA = "a" * 64


def row(**changes):
    value = {
        "observation_id": "vector-1-target-1",
        "game_id": "game-1",
        "release_id": "NFL_REV2_CAL_20261024",
        "target_vector_id": "vector-1",
        "target_schema_id": "score-outcome-v1",
        "target_id": "target-1",
        "target_label": "home=21,away=17",
        "target_probability": 0.6,
        "forecast_source_sha256": SHA,
        "model_code_sha256": SHA,
        "feature_cutoff_utc": "2026-11-18T15:00:00Z",
        "forecast_time_utc": "2026-11-18T16:00:00Z",
        "outcome_observed_utc": "2026-11-19T04:00:00Z",
    }
    value.update(changes)
    return value


class JointTargetBoundaryTests(unittest.TestCase):
    def test_compatible_vector_is_only_validated(self):
        result = preflight_joint_target_vectors(
            [row(), row(
                observation_id="vector-1-target-2",
                target_id="target-2",
                target_label="home=24,away=20",
                target_probability=0.4,
            )],
            asof_utc="2026-11-18T18:00:00Z",
        )
        self.assertTrue(result["preflight_passed"])
        self.assertEqual(result["vector_count"], 1)
        self.assertFalse(result["joint_distribution_computed"])
        self.assertFalse(result["probabilities_changed"])

    def test_mixed_schemas_fail_closed(self):
        result = preflight_joint_target_vectors(
            [row(), row(
                observation_id="vector-1-target-2",
                target_id="target-2",
                target_schema_id="outcome-v2",
                target_probability=0.4,
            )],
            asof_utc="2026-11-18T18:00:00Z",
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("MIXED_TARGET_SCHEMAS", result["reasons"])

    def test_mass_and_lookahead_fail_closed(self):
        result = preflight_joint_target_vectors(
            [row(
                target_probability=0.7,
                feature_cutoff_utc="2026-11-18T17:00:00Z",
                outcome_observed_utc="2026-11-18T15:59:00Z",
            )],
            asof_utc="2026-11-18T18:00:00Z",
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("TARGET_VECTOR_MASS_NOT_ONE", result["reasons"])
        self.assertIn("FEATURE_AFTER_FORECAST", result["reason_counts"])
        self.assertIn("OUTCOME_NOT_AFTER_FORECAST", result["reason_counts"])

    def test_duplicate_target_and_hash_failures_do_not_mutate_input(self):
        rows = [row(), row(
            observation_id="vector-1-target-2",
            target_id="target-1",
            target_probability=0.4,
            forecast_source_sha256="bad",
        )]
        original = copy.deepcopy(rows)
        result = preflight_joint_target_vectors(
            rows, asof_utc="2026-11-18T18:00:00Z"
        )
        self.assertFalse(result["preflight_passed"])
        self.assertIn("DUPLICATE_TARGET_ID", result["reason_counts"])
        self.assertIn("INVALID_FORECAST_SOURCE_SHA256", result["reason_counts"])
        self.assertEqual(rows, original)

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            preflight_joint_target_vectors({}, asof_utc="2026-11-18T18:00:00Z")


if __name__ == "__main__":
    unittest.main()
