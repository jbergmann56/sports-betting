import unittest

from research.nfl.support_attribution import classify_joint_tail, validate_prior_only_boundary


def row(game, forecast, outcome, feature=None):
    return {
        "game_id": game,
        "forecast_time_utc": forecast,
        "feature_cutoff_utc": feature or "2024-09-01T10:00:00Z",
        "outcome_observed_utc": outcome,
    }


class TailAttributionTests(unittest.TestCase):
    def test_prior_zero_is_inherited_support(self):
        result = classify_joint_tail(
            [0.6, 0.4, 0.0], [0.5, 0.5, 0.0],
            [(1, 1), (1, -1), (-1, 1)], (-1, 1))
        self.assertEqual(result["origin"], "IMMUTABLE_PRIOR_SUPPORT")
        self.assertEqual(result["prior_cell_mass"], 0.0)
        self.assertEqual(result["projected_cell_mass"], 0.0)

    def test_projection_can_create_zero_from_positive_prior(self):
        result = classify_joint_tail(
            [0.5, 0.5], [1.0, 0.0], [(1, 1), (-1, -1)], (-1, -1))
        self.assertEqual(result["origin"], "V1_PROJECTION_CONSTRAINT")
        self.assertEqual(result["prior_cell_mass"], 0.5)

    def test_near_zero_origin_is_not_called_exact_zero(self):
        result = classify_joint_tail(
            [1.0 - 1e-14, 1e-14], [1.0, 0.0],
            [(1, 1), (-1, -1)], (-1, -1), near_zero_tolerance=1e-12)
        self.assertEqual(result["origin"], "V1_PROJECTION_CONSTRAINT")
        self.assertTrue(result["prior_near_zero"])
        self.assertTrue(result["projected_exact_zero"])

    def test_classifier_rejects_nonprobability_inputs(self):
        with self.assertRaises(ValueError):
            classify_joint_tail([0.4, 0.4], [0.5, 0.5], [(1, 1), (-1, -1)], (1, 1))


class BoundaryTests(unittest.TestCase):
    def training(self):
        return [row("train", "2024-09-01T10:00:00Z", "2024-09-01T14:00:00Z")]

    def validation(self):
        return [row("valid", "2024-09-08T10:00:00Z", "2024-09-08T14:00:00Z")]

    def test_prior_only_boundary_passes(self):
        result = validate_prior_only_boundary(
            self.training(), self.validation(),
            audit_cutoff_utc="2024-09-30T00:00:00Z")
        self.assertEqual(result["support_fit_source"], "training_rows_only")
        self.assertFalse(result["validation_outcomes_used_for_fit"])

    def test_overlap_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "GAME_OVERLAP"):
            validate_prior_only_boundary(
                self.training(), [self.training()[0]],
                audit_cutoff_utc="2024-09-30T00:00:00Z")

    def test_validation_before_training_outcome_is_rejected(self):
        validation = [row("valid", "2024-09-01T12:00:00Z", "2024-09-02T12:00:00Z")]
        with self.assertRaisesRegex(ValueError, "OUTCOME_AFTER_VALIDATION_FORECAST"):
            validate_prior_only_boundary(
                self.training(), validation,
                audit_cutoff_utc="2024-09-30T00:00:00Z")

    def test_feature_after_forecast_is_rejected(self):
        training = [row("train", "2024-09-01T10:00:00Z", "2024-09-01T14:00:00Z",
                        feature="2024-09-01T11:00:00Z")]
        with self.assertRaisesRegex(ValueError, "FEATURE_AFTER_FORECAST"):
            validate_prior_only_boundary(
                training, self.validation(),
                audit_cutoff_utc="2024-09-30T00:00:00Z")


if __name__ == "__main__":
    unittest.main()