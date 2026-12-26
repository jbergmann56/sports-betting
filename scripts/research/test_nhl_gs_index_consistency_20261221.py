import unittest

from nhl_gs_index_consistency_20261221 import audit


class IndexConsistencyTest(unittest.TestCase):
    def fixture(self):
        index = {
            "reviewed_on": "2026-12-21T00:00:00-06:00",
            "sync_status": {
                "operational_shared_modeldata_import_readback_verified": False,
                "exact_frozen_historical_v15_forecast_ledger_available": False,
                "independent_original_gs_spread_checkpoint_available": True,
                "prospective_timestamped_paired_gs_quotes_collected": False,
                "historical_v15_artifact_search_completed": True,
                "prospective_paired_cohort_protocol_registered": True,
                "prospective_paired_cohort_protocol_path": "docs/protocol.md",
                "prospective_paired_cohort_qualifying_slates_at_registration": 0,
                "recency_sensitivity_protocol_path": "docs/recency.md",
            },
            "gs_20261221_0000": {
                "checkpoint_ct": "2026-12-21T00:00:00-06:00",
                "sha256": {"docs/result.json": "a" * 64},
                "result": {"eligible_dates_added": 0},
            },
        }
        paths = {"docs/protocol.md", "docs/recency.md", "docs/result.json"}
        plan = "22:00 opening 23:00 CST checkpoint " + " ".join(
            f"P{i}" for i in range(6)
        )
        return index, paths, plan

    def test_consistent_fixture_passes(self):
        result = audit(*self.fixture())
        self.assertTrue(result["passed"])
        self.assertEqual(result["metrics"]["missing_referenced_paths"], 0)
        self.assertEqual(result["metrics"]["positive_eligibility_claims"], [])

    def test_stale_review_and_missing_reference_fail(self):
        index, paths, plan = self.fixture()
        index["reviewed_on"] = "2026-12-20T05:00:00-06:00"
        paths.remove("docs/result.json")
        result = audit(index, paths, plan)
        self.assertFalse(result["passed"])
        self.assertIn(
            "reviewed_on precedes the latest timestamped checkpoint",
            result["errors"],
        )
        self.assertEqual(result["metrics"]["missing_referenced_paths"], 1)

    def test_positive_admission_conflict_fails(self):
        index, paths, plan = self.fixture()
        index["gs_20261221_0000"]["result"]["eligible_dates_added"] = 1
        result = audit(index, paths, plan)
        self.assertFalse(result["passed"])
        self.assertIn(
            "positive prospective admission conflicts with registered zero-slate baseline",
            result["errors"],
        )


if __name__ == "__main__":
    unittest.main()
