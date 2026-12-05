"""Synthetic tests for the research-only NFL modeldata preflight."""
import copy
import unittest

from research.nfl.modeldata_manifest import preflight_export


SHA = "a" * 64


def candidate(**changes):
    row = {
        "forecast_id": "forecast-champion",
        "game_id": "game-1",
        "quote_id": "quote-1",
        "release_id": "NFL_REV2_CAL_20261024",
        "role": "CHAMPION",
        "market": "Spread",
        "side": "Home",
        "line": -3.5,
        "odds": -110,
        "source_metadata_verified": True,
        "features_pregame_verified": True,
        "probability_basis": "UNCONDITIONAL_WIN_PUSH_LOSS",
        "p_win": 0.45,
        "p_push": 0.05,
        "p_loss": 0.50,
        "kickoff_utc": "2026-11-19T01:00:00Z",
        "scored_at_utc": "2026-11-18T17:01:00Z",
    }
    document = {
        "schema_version": 1,
        "export_id": "synthetic-candidate",
        "export_sha256": SHA,
        "audit_cutoff_utc": "2026-11-18T18:00:00Z",
        "releases": {
            "CHAMPION": "NFL_REV2_CAL_20261024",
            "CHALLENGER": "NFL_W8_FULL_SLOPE_20261026",
        },
        "model_scores": [row],
        "feature_manifest": [{
            "forecast_id": "forecast-champion",
            "game_id": "game-1",
            "market": "Spread",
            "side": "Home",
            "line": -3.5,
            "odds": -110,
            "feature_cutoff_utc": "2026-11-18T16:30:00Z",
            "source_available_utc": "2026-11-18T16:40:00Z",
            "run_input_sha256": SHA,
        }],
        "quote_manifest": [{
            "quote_id": "quote-1",
            "game_id": "game-1",
            "market": "Spread",
            "side": "Home",
            "line": -3.5,
            "odds": -110,
            "quote_captured_utc": "2026-11-18T16:59:00Z",
            "received_utc": "2026-11-18T17:00:00Z",
            "quote_payload_sha256": SHA,
            "source_sha256": SHA,
        }],
        "outcome_manifest": [{
            "game_id": "game-1",
            "observed_utc": "2026-11-19T04:00:00Z",
            "source_sha256": SHA,
        }],
    }
    document.update(changes)
    return document


class ModeldataManifestTests(unittest.TestCase):
    def test_complete_candidate_is_only_preflighted(self):
        result = preflight_export(candidate())
        self.assertTrue(result["preflight_passed"])
        self.assertEqual(result["complete_rows"], 1)
        self.assertFalse(result["modeldata_export_admitted"])
        self.assertFalse(result["production_authority"])
        self.assertFalse(result["performance_computed"])

    def test_missing_immutable_source_fields_fail_closed(self):
        document = candidate()
        document["feature_manifest"][0].pop("run_input_sha256")
        document["quote_manifest"][0].pop("quote_payload_sha256")
        result = preflight_export(document)
        self.assertFalse(result["preflight_passed"])
        self.assertIn("INVALID_FEATURE_HASH", result["reason_counts"])
        self.assertIn("INVALID_QUOTE_HASH", result["reason_counts"])

    def test_late_score_and_future_feature_are_rejected(self):
        document = candidate()
        document["model_scores"][0]["scored_at_utc"] = "2026-11-19T01:01:00Z"
        document["feature_manifest"][0]["source_available_utc"] = "2026-11-19T01:02:00Z"
        result = preflight_export(document)
        self.assertFalse(result["preflight_passed"])
        self.assertIn("SCORE_NOT_PREGAME", result["reason_counts"])
        self.assertIn("FEATURE_SOURCE_AFTER_SCORE", result["reason_counts"])

    def test_release_probability_and_outcome_contract_fail_closed(self):
        document = candidate()
        document["model_scores"][0]["release_id"] = "unapproved"
        document["model_scores"][0]["probability_basis"] = "CONDITIONAL_DECISIVE"
        document["outcome_manifest"][0]["observed_utc"] = None
        result = preflight_export(document)
        self.assertFalse(result["preflight_passed"])
        self.assertIn("RELEASE_MISMATCH", result["reason_counts"])
        self.assertIn("PROBABILITY_BASIS_UNVERIFIED", result["reason_counts"])
        self.assertIn("INVALID_OUTCOME_TIME", result["reason_counts"])

    def test_manifest_identity_and_outcome_chronology_fail_closed(self):
        document = candidate()
        document["quote_manifest"][0]["game_id"] = "other-game"
        result = preflight_export(document)
        self.assertFalse(result["preflight_passed"])
        self.assertIn("QUOTE_GAME_MISMATCH", result["reason_counts"])

        document = candidate()
        document["outcome_manifest"][0]["observed_utc"] = "2026-11-18T23:00:00Z"
        result = preflight_export(document)
        self.assertFalse(result["preflight_passed"])
        self.assertIn("OUTCOME_BEFORE_KICKOFF", result["reason_counts"])

    def test_duplicate_and_missing_links_are_reported_without_mutation(self):
        document = candidate()
        original = copy.deepcopy(document)
        document["model_scores"].append(copy.deepcopy(document["model_scores"][0]))
        document["feature_manifest"] = []
        result = preflight_export(document)
        self.assertEqual(document["model_scores"], original["model_scores"] + [original["model_scores"][0]])
        self.assertEqual(document["feature_manifest"], [])
        self.assertFalse(result["preflight_passed"])
        self.assertIn("DUPLICATE_FORECAST_IDENTITY", result["reasons"])
        self.assertIn("NO_FEATURE_MANIFEST_ROWS", result["reasons"])
        self.assertIn("MISSING_FEATURE_MANIFEST", result["reason_counts"])

    def test_invalid_input_is_not_silently_accepted(self):
        with self.assertRaises(ValueError):
            preflight_export([], asof_utc="2026-11-18T18:00:00Z")


if __name__ == "__main__":
    unittest.main()
