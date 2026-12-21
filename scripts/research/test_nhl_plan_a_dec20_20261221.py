import importlib.util
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("analysis", HERE / "nhl_plan_a_dec20_20261221.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class PlanADec20Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = MOD.analyze(HERE.parent.parent / "NHL_Betsheet_2026-12-20_Updated.json")

    def test_dec20_cohort(self) -> None:
        result = self.result
        self.assertEqual(result["population"]["games"], 8)
        self.assertEqual(result["population"]["total_outcomes_over_push_under"], [4, 0, 4])
        self.assertEqual(len(result["rows"]), 56)
        self.assertIs(result["source"]["private_fields_excluded"], True)
        self.assertEqual(result["comparisons"]["ML Week 8 Structural"]["augmented"]["brier"]["clusters"], 12)
        self.assertTrue(all(v["augmented_n"] == 82 for v in result["conditional_totals"].values()))

    def test_probability_and_release_contracts(self) -> None:
        for row in self.result["rows"]:
            self.assertAlmostEqual(sum(row["probabilities_win_push_loss"]), 1.0, places=12)
            self.assertEqual(row["release"], self.result["releases"][f'{row["market"]} {row["model"]}'])
            self.assertNotIn("cash", row)
            self.assertNotIn("odds", row)
            self.assertNotIn("ev", row)


if __name__ == "__main__":
    unittest.main()
