"""Synthetic boundary tests for scenario-keyed NFL research sizing."""
import copy
import unittest

from research.nfl.kelly_guard import align_sizing_inputs


def example(**changes):
    args = {
        "scenario_ids": ["home_win", "away_win"],
        "contract_ids": ["spread_home", "moneyline_home"],
        "probabilities_by_scenario": {"home_win": .6, "away_win": .4},
        "returns_by_scenario": {
            "home_win": {"spread_home": .9, "moneyline_home": 1.2},
            "away_win": {"spread_home": -1, "moneyline_home": -1},
        },
        "existing_returns_by_scenario": {"home_win": .1, "away_win": -.2},
    }
    args.update(changes)
    return args


class KellyInputGuardTests(unittest.TestCase):
    def test_keyed_reverse_insertion_cannot_reverse_exposure(self):
        args = example(existing_returns_by_scenario={"away_win": -.2, "home_win": .1})
        result = align_sizing_inputs(**args)
        self.assertEqual(result["existing_returns"], [.1, -.2])
        self.assertEqual(result["scenario_ids"], ["home_win", "away_win"])
        self.assertFalse(result["optimizer_run"])
        self.assertFalse(result["production_authority"])

    def test_duplicate_contract_ids_rejected_before_output(self):
        with self.assertRaisesRegex(ValueError, "DUPLICATE_CONTRACT_IDS"):
            align_sizing_inputs(**example(contract_ids=["spread_home", "spread_home"]))

    def test_missing_extra_exposure_or_unkeyed_list_rejected(self):
        for exposure in ({"home_win": .1}, {"home_win": .1, "away_win": -.2, "other": 0}, [.1, -.2]):
            with self.subTest(exposure=exposure), self.assertRaisesRegex(ValueError, "SCENARIO_KEY_MISMATCH"):
                align_sizing_inputs(**example(existing_returns_by_scenario=exposure))

    def test_duplicate_scenario_and_missing_return_contract_rejected(self):
        with self.assertRaisesRegex(ValueError, "DUPLICATE_SCENARIO_IDS"):
            align_sizing_inputs(**example(scenario_ids=["home_win", "home_win"]))
        broken = example()["returns_by_scenario"].copy()
        broken["away_win"] = {"spread_home": -1}
        with self.assertRaisesRegex(ValueError, "CONTRACT_KEY_MISMATCH"):
            align_sizing_inputs(**example(returns_by_scenario=broken))

    def test_invalid_probability_exposure_and_return_rejected(self):
        for changes in (
            {"probabilities_by_scenario": {"home_win": .8, "away_win": .4}},
            {"existing_returns_by_scenario": {"home_win": .1, "away_win": -1}},
            {"existing_returns_by_scenario": {"home_win": .1, "away_win": float("nan")}},
            {"returns_by_scenario": {"home_win": {"spread_home": float("inf"), "moneyline_home": 1.2},
                                     "away_win": {"spread_home": -1, "moneyline_home": -1}}},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                align_sizing_inputs(**example(**changes))

    def test_alignment_not_mutation_or_allocation(self):
        args = example()
        original = copy.deepcopy(args)
        result = align_sizing_inputs(**args)
        self.assertEqual(args, original)
        self.assertEqual(result["returns"], [[.9, 1.2], [-1., -1.]])
        self.assertNotIn("fractions", result)
        self.assertNotIn("adjusted_kelly", result)


if __name__ == "__main__":
    unittest.main()
