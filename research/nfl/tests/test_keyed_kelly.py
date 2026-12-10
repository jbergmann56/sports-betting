"""Exact mathematical regression cases for the research-only optimizer."""
import copy
import itertools
import unittest

from research.nfl.keyed_kelly import optimize_keyed_scenarios


def case(exposure=None, contracts=("one",)):
    probabilities = {"win": .55, "push": .05, "loss": .4}
    outcomes = {"win": 10/11, "push": 0., "loss": -1.}
    return dict(
        scenario_ids=list(probabilities), contract_ids=list(contracts),
        probabilities_by_scenario=probabilities,
        returns_by_scenario={s: {c: r for c in contracts} for s, r in outcomes.items()},
        existing_returns_by_scenario={s: (exposure or {}).get(s, 0.) for s in probabilities},
        calibration_validated=True)


class KeyedKellyTests(unittest.TestCase):
    def test_exact_refund_optimum_and_existing_same_contract(self):
        exact = (.55 * (10/11) - .4) / ((10/11) * .95)
        a = optimize_keyed_scenarios(**case())
        b = optimize_keyed_scenarios(**case({"win": .04 * 10/11, "push": 0., "loss": -.04}))
        self.assertAlmostEqual(a["fractions"]["one"], exact, delta=2e-6)
        self.assertAlmostEqual(b["fractions"]["one"], exact-.04, delta=2e-6)
        self.assertAlmostEqual(a["expected_log_growth"], b["expected_log_growth"], places=10)
        self.assertFalse(a["production_authority"])
        self.assertFalse(a["wagering_authorized"])

    def test_keyed_mapping_and_scenario_order_cannot_reverse_exposure(self):
        data = case({"win": .04 * 10/11, "push": 0., "loss": -.04})
        expected = optimize_keyed_scenarios(**data)
        data["existing_returns_by_scenario"] = dict(reversed(list(data["existing_returns_by_scenario"].items())))
        data["returns_by_scenario"] = dict(reversed(list(data["returns_by_scenario"].items())))
        data["scenario_ids"].reverse()
        actual = optimize_keyed_scenarios(**data)
        self.assertAlmostEqual(actual["fractions"]["one"], expected["fractions"]["one"], places=10)
        self.assertAlmostEqual(actual["expected_log_growth"], expected["expected_log_growth"], places=12)

    def test_positional_exposure_rejected_even_when_length_matches(self):
        data = case()
        data["existing_returns_by_scenario"] = [0., 0., 0.]
        with self.assertRaisesRegex(ValueError, "SCENARIO_KEY_MISMATCH"):
            optimize_keyed_scenarios(**data)

    def test_duplicate_contracts_rejected_before_mapping(self):
        with self.assertRaisesRegex(ValueError, "DUPLICATE_CONTRACT_IDS"):
            optimize_keyed_scenarios(**case(contracts=("duplicate", "duplicate")))

    def test_identical_returns_keep_both_unique_ids_and_exact_aggregate(self):
        output = optimize_keyed_scenarios(**case(contracts=("ml", "spread")))
        self.assertEqual(set(output["fractions"]), {"ml", "spread"})
        exact = (.55 * 10/11 - .4) / ((10/11) * .95)
        self.assertAlmostEqual(sum(output["fractions"].values()), exact, delta=2e-6)

    def test_independent_binary_games_match_closed_form_optimum(self):
        # At even odds and p=.6 the symmetric two-game optimum is
        # (2p-1)/(2*(p*p+(1-p)*(1-p))) = .192307... per game.
        p = .6
        scenarios = list(itertools.product((1., -1.), repeat=2))
        data = dict(scenario_ids=[str(i) for i in range(4)], contract_ids=["a", "b"],
                    probabilities_by_scenario={str(i): (p if a > 0 else 1-p)*(p if b > 0 else 1-p)
                                               for i, (a,b) in enumerate(scenarios)},
                    returns_by_scenario={str(i): {"a": a, "b": b} for i,(a,b) in enumerate(scenarios)},
                    existing_returns_by_scenario={str(i): 0. for i in range(4)},
                    calibration_validated=True)
        output = optimize_keyed_scenarios(**data)
        # Derivative: p^2/(1+2f) - (1-p)^2/(1-2f) = 0.
        exact = (2*p-1)/(2*(p*p+(1-p)*(1-p)))
        for value in output["fractions"].values():
            self.assertAlmostEqual(value, exact, delta=2e-6)

    def test_negative_edge_gets_zero(self):
        data = case()
        data["probabilities_by_scenario"] = {"win": .4, "push": .05, "loss": .55}
        self.assertAlmostEqual(optimize_keyed_scenarios(**data)["fractions"]["one"], 0., places=10)

    def test_gates_remain_blocked_without_evidence(self):
        data = case()
        data["calibration_validated"] = False
        self.assertFalse(optimize_keyed_scenarios(**data)["optimizer_run"])
        data["calibration_validated"] = True
        data["existing_returns_by_scenario"] = None
        self.assertFalse(optimize_keyed_scenarios(**data)["optimizer_run"])

    def test_invalid_keys_probabilities_and_bankroll_rejected(self):
        for field, value in [
            ("existing_returns_by_scenario", {"win": 0., "push": 0.}),
            ("probabilities_by_scenario", {"win": .6, "push": .05, "loss": .4}),
            ("existing_returns_by_scenario", {"win": 0., "push": 0., "loss": -1.})]:
            with self.subTest(field=field):
                data = case()
                data[field] = value
                with self.assertRaises(ValueError):
                    optimize_keyed_scenarios(**data)

    def test_existing_liability_enforces_positive_wealth(self):
        data = case({"win": 0., "push": 0., "loss": -.9})
        # Even a strong synthetic edge must respect the loss-state liability.
        data["probabilities_by_scenario"] = {"win": .99, "push": .005, "loss": .005}
        output = optimize_keyed_scenarios(**data)
        self.assertLess(output["fractions"]["one"], .1)
        self.assertGreater(output["minimum_bankroll_multiple"], 0.)

    def test_input_is_not_mutated(self):
        data = case()
        before = copy.deepcopy(data)
        optimize_keyed_scenarios(**data)
        self.assertEqual(data, before)


if __name__ == "__main__":
    unittest.main()
