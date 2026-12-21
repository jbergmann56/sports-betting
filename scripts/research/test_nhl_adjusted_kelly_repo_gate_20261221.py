import importlib.util
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "gate", HERE / "nhl_adjusted_kelly_repo_gate_20261221.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class NhlAdjustedKellyRepoGateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = MOD.analyze()

    def test_all_pinned_trees_are_complete(self) -> None:
        coverage = self.result["coverage"]
        self.assertEqual(coverage["branch_heads"], 17)
        self.assertEqual(coverage["complete_recursive_trees"], 17)
        self.assertEqual(len({row["head"] for row in self.result["branches"]}), 17)

    def test_no_approved_nhl_solver_is_recovered(self) -> None:
        coverage = self.result["coverage"]
        self.assertEqual(coverage["nhl_paths"], 3)
        self.assertEqual(coverage["nhl_approved_executable_solver_or_generator_paths"], 0)
        self.assertIn("Keep sizing blocked", self.result["decision"])

    def test_foreign_sport_code_is_not_substituted(self) -> None:
        classes = {row["classification"] for row in self.result["path_classification"]}
        self.assertTrue({"foreign_nba", "foreign_nfl", "foreign_ncaafb", "foreign_parlay"}.issubset(classes))
        self.assertIn("Adjusted Kelly certification or calculation", self.result["explicitly_not_supported"])

    def test_runtime_contract_fails_closed(self) -> None:
        findings = " ".join(row["finding"] for row in self.result["runtime_fail_closed_guards"])
        self.assertIn("adjusted_kelly=None", findings)
        self.assertIn("method and certification", findings)
        self.assertIn("never computes it", findings)


if __name__ == "__main__":
    unittest.main()
