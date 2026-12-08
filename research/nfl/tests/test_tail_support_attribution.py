import copy
import unittest

from research.nfl.evaluate_tail_support_attribution import attribute_export, CANDIDATE_ID


def payload():
    return {
        "candidate_id": CANDIDATE_ID,
        "source_sha256": {"source": "a" * 64},
        "audit_cutoff_utc": "2024-09-30T00:00:00Z",
        "rows": [{
            "row_id": "r1", "branch": "market",
            "market_pair": "Spread / Total", "game_id": "g1",
            "forecast_time_utc": "2024-09-08T10:00:00Z",
            "feature_cutoff_utc": "2024-09-08T09:00:00Z",
            "quote_cutoff_utc": "2024-09-08T09:30:00Z",
            "outcome_observed_utc": "2024-09-08T14:00:00Z",
            "prior_weights": [0.5, 0.5],
            "projected_weights": [1.0, 0.0],
            "settlement_cells": [[1, 1], [-1, -1]],
            "observed_cell": [-1, -1],
        }],
    }


class TailRunnerTests(unittest.TestCase):
    def test_attributes_and_aggregates_without_fitting(self):
        result = attribute_export(payload())
        self.assertEqual(result["rows"], 1)
        self.assertEqual(result["counts"]["market|Spread / Total|V1_PROJECTION_CONSTRAINT"], 1)
        self.assertFalse(result["outcome_used_for_fit"])
        self.assertFalse(result["probabilities_changed"])

    def test_prior_support_origin_is_preserved(self):
        data = payload()
        row = data["rows"][0]
        row["prior_weights"] = [1.0, 0.0]
        row["projected_weights"] = [1.0, 0.0]
        result = attribute_export(data)
        self.assertEqual(result["row_results"][0]["origin"], "IMMUTABLE_PRIOR_SUPPORT")

    def test_duplicate_row_ids_rejected(self):
        data = payload()
        data["rows"].append(copy.deepcopy(data["rows"][0]))
        with self.assertRaisesRegex(ValueError, "DUPLICATE_OR_INVALID_ROW_ID"):
            attribute_export(data)

    def test_point_in_time_failure_rejected(self):
        data = payload()
        data["rows"][0]["quote_cutoff_utc"] = "2024-09-08T11:00:00Z"
        with self.assertRaisesRegex(ValueError, "POINT_IN_TIME_ORDERING_FAILED"):
            attribute_export(data)

    def test_missing_source_manifest_rejected(self):
        data = payload(); del data["source_sha256"]
        with self.assertRaisesRegex(ValueError, "SOURCE_HASH_MANIFEST_REQUIRED"):
            attribute_export(data)


if __name__ == "__main__":
    unittest.main()