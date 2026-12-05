import copy
import unittest

from research.nfl.physical_scenarios import build_physical_scenarios
from research.nfl.keyed_kelly import optimize_keyed_scenarios


def contract(cid, market="Moneyline", side="Home", line=None, odds=-110, game="g"):
    return dict(contract_id=cid, game_id=game, market=market, side=side, line=line, odds=odds)


def args():
    return dict(run_id="synthetic-v1", games={"g": [(24,21,.55),(22,22,.05),(21,24,.4)]},
                contracts=[contract("ml")], candidate_ids=["ml"], existing_positions=[])


class PhysicalScenarioTests(unittest.TestCase):
    def test_physical_scores_to_exact_optimizer_with_existing_exposure(self):
        a=args()
        a["existing_positions"]=[dict(position_id="p",contract_id="ml",fraction=.04)]
        bundle=build_physical_scenarios(**a)
        output=optimize_keyed_scenarios(**bundle["optimizer_inputs"],calibration_validated=True)
        exact=(.55*(10/11)-.4)/((10/11)*.95)-.04
        self.assertAlmostEqual(output["fractions"]["ml"],exact,delta=2e-6)
        self.assertFalse(bundle["input_identity_authenticated"])
        self.assertFalse(output["production_authority"])

    def test_spread_moneyline_total_and_both_sides_settle_same_score(self):
        a=args(); a["games"]={"g":[(24,21,1.)]}
        a["contracts"]=[contract("sh","Spread","Home",-3),contract("sa","Spread","Away",3),
                        contract("mh"),contract("ma",side="Away",odds=110),
                        contract("over","Total","Over",45),contract("under","Total","Under",45)]
        a["candidate_ids"]=[c["contract_id"] for c in a["contracts"]]
        b=build_physical_scenarios(**a)["optimizer_inputs"]
        row=next(iter(b["returns_by_scenario"].values()))
        self.assertEqual(row,dict(sh=0.,sa=0.,mh=10/11,ma=-1.,over=0.,under=0.))

    def test_distinct_game_joint_enumeration_is_explicit_and_matches_probabilities(self):
        a=args(); a["games"]={"g":[(1,0,.6),(0,1,.4)],"h":[(1,0,.7),(0,1,.3)]}
        a["contracts"].append(contract("other",game="h"));a["candidate_ids"].append("other")
        with self.assertRaisesRegex(ValueError,"DEPENDENCE_UNSPECIFIED"):
            build_physical_scenarios(**a)
        b=build_physical_scenarios(**a,independent_games=True)
        self.assertEqual(b["joint_states"],4)
        p=sorted(b["optimizer_inputs"]["probabilities_by_scenario"].values())
        for actual,expected in zip(p,sorted([.42,.18,.28,.12])):
            self.assertAlmostEqual(actual,expected)
        # End-to-end symmetric even-odds case has a closed-form optimum.
        a["games"]["h"]=[(1,0,.6),(0,1,.4)]
        for c in a["contracts"]:c["odds"]=100
        symmetric=build_physical_scenarios(**a,independent_games=True)
        optimized=optimize_keyed_scenarios(**symmetric["optimizer_inputs"],calibration_validated=True)
        exact=(2*.6-1)/(2*(.6**2+.4**2))
        for fraction in optimized["fractions"].values():
            self.assertAlmostEqual(fraction,exact,delta=2e-6)

    def test_marginal_and_input_order_preserve_identity_and_returns(self):
        a=args(); before=copy.deepcopy(a)
        b=build_physical_scenarios(**a)
        a["games"]["g"].reverse()
        c=build_physical_scenarios(**a)
        self.assertEqual(b,c)
        self.assertEqual(before["contracts"],a["contracts"])

    def test_duplicate_physical_states_are_aggregated_without_extra_observations(self):
        a=args();b=build_physical_scenarios(**a)
        a["games"]["g"]=[(24,21,.2),(24,21,.35),(22,22,.05),(21,24,.4)]
        c=build_physical_scenarios(**a)
        self.assertEqual(c["joint_states"],3)
        self.assertEqual(b,c)

    def test_exposure_on_unselected_contract_uses_correct_physical_game(self):
        a=args(); a["contracts"].append(contract("away",side="Away"))
        a["existing_positions"]=[dict(position_id="p",contract_id="away",fraction=.04)]
        b=build_physical_scenarios(**a)["optimizer_inputs"]
        for sid,row in b["returns_by_scenario"].items():
            expected=(-.04 if row["ml"]>0 else .04*10/11 if row["ml"]<0 else 0.)
            self.assertAlmostEqual(b["existing_returns_by_scenario"][sid],expected)

    def test_unknown_exposure_and_duplicate_position_contract_ids_rejected(self):
        for modify in [
            lambda a:a.update(existing_positions=None),
            lambda a:a["contracts"].append(a["contracts"][0].copy()),
            lambda a:a.update(existing_positions=[dict(position_id="p",contract_id="missing",fraction=.1)]),
            lambda a:a.update(existing_positions=[dict(position_id="p",contract_id="ml",fraction=.1)]*2)]:
            a=args();modify(a)
            with self.assertRaises(ValueError):build_physical_scenarios(**a)

    def test_bad_scores_mass_line_side_and_odds_rejected(self):
        for states in [[(-1,0,1.)],[(.5,0,1.)],[(1,0,.9)],[(1,0,-.1),(0,1,1.1)]]:
            a=args();a["games"]["g"]=states
            with self.assertRaises(ValueError):build_physical_scenarios(**a)
        for changes in [dict(side="Over"),dict(line=0.),dict(odds=0.),dict(odds=float("nan"))]:
            a=args();a["contracts"][0].update(changes)
            with self.assertRaises(ValueError):build_physical_scenarios(**a)

    def test_state_limit_prevents_unbounded_cross_game_expansion(self):
        a=args();a["games"]["h"]=a["games"]["g"]
        with self.assertRaisesRegex(ValueError,"STATE_LIMIT"):
            build_physical_scenarios(**a,independent_games=True,max_states=8)



class DependenceScoreTests(unittest.TestCase):
    def test_identical_binary_events_joint_score_and_impossible_mass(self):
        from research.nfl.scenario_dependence import joint_scores, impossible_spread_ml_mass
        import numpy as np
        table=np.diag([.6,0.,.4])
        r=joint_scores(table,(1,1))
        self.assertAlmostEqual(r["logloss_delta"],np.log(.6))
        self.assertAlmostEqual(r["total_variation"],.48)
        mass,_=impossible_spread_ml_mass(0.,np.outer(table.sum(1),table.sum(0)))
        self.assertAlmostEqual(mass,.48)

    def test_independent_reference_is_unchanged(self):
        from research.nfl.scenario_dependence import joint_scores
        import numpy as np
        r=joint_scores(np.outer([.5,.1,.4],[.4,.2,.4]),(-1,0))
        self.assertAlmostEqual(r["logloss_delta"],0.)
        self.assertAlmostEqual(r["brier9_delta"],0.)
        self.assertAlmostEqual(r["total_variation"],0.)

    def test_zero_joint_outcome_has_explicit_floor(self):
        from research.nfl.scenario_dependence import joint_scores
        import numpy as np
        r=joint_scores(np.diag([.6,0.,.4]),(1,-1))
        self.assertTrue(r["joint_observed_zero"])
        self.assertTrue(r["floor_applied"])
        self.assertAlmostEqual(r["joint_logloss"],-np.log(1e-9))

    def test_favorite_and_underdog_containment_regions(self):
        from research.nfl.scenario_dependence import impossible_spread_ml_mass
        import numpy as np
        _,favorite=impossible_spread_ml_mass(-3.5,np.ones((3,3))/9)
        _,underdog=impossible_spread_ml_mass(3.5,np.ones((3,3))/9)
        self.assertFalse(favorite[0,2])  # favorite cannot cover and lose ML
        self.assertFalse(underdog[2,0])  # underdog cannot lose spread and win ML
if __name__=="__main__":unittest.main()
