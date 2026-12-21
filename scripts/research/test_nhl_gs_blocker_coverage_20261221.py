import importlib.util
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "coverage", HERE / "nhl_gs_blocker_coverage_20261221.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class GrandSalamiBlockerCoverageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = MOD.analyze()

    def test_population_matches_committed_readiness_result(self) -> None:
        self.assertEqual(self.result["population"]["dates"], 4)
        self.assertEqual(self.result["population"]["games"], 30)
        self.assertEqual(self.result["population"]["direct_total_sides"], 8)
        self.assertEqual(self.result["population"]["constituent_total_sides"], 60)

    def test_structural_controls_are_present(self) -> None:
        self.assertEqual(self.result["available_controls"], {
            "dates_with_direct_pair": 4,
            "dates_with_strictly_prior_features": 4,
            "dates_with_run_start_before_puck": 4,
        })

    def test_all_eight_primary_gates_remain_blocked(self) -> None:
        gates = self.result["primary_gate_coverage"]
        self.assertEqual(len(gates), 8)
        self.assertTrue(all(row["dates_passing"] == 0 for row in gates))
        self.assertTrue(all(row["dates_blocked"] == 4 for row in gates))
        self.assertTrue(all(row["missing_primary_gate_count"] == 8 for row in self.result["per_date"]))

    def test_no_prospective_or_authority_effect(self) -> None:
        self.assertEqual(self.result["population"]["eligible_dates"], 0)
        self.assertEqual(self.result["population"]["prospective_rows_added"], 0)
        self.assertEqual(self.result["authority_effect"], "none")


if __name__ == "__main__":
    unittest.main()
