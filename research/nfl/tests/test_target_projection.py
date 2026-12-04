import copy
import unittest
import numpy as np
import pandas as pd
from research.nfl.target_projection import project_targets
from research.nfl.evaluate_projected_branches import paired_rows, compare
from research.nfl.loss_decomposition import loss_components
from research.nfl.push_calibration_audit import line_population, wilson, binary_scores, training_reference


class ProjectionTests(unittest.TestCase):
    def args(self):
        return dict(margin=np.array([-7,-3,0,3,7]), total=np.array([35,39,42,45,49]),
                    prior=np.array([.2,.2,.05,.25,.3]), home_spread=3.5,
                    total_line=42, targets=np.array([.6,.6,.6]))

    def test_analytic_incompatible_containment_projection(self):
        # Spread cover equals ML win on this support. Nearest (.2,.8) is (.5,.5).
        r = project_targets([-7,7],[35,49],[.5,.5],home_spread=3.5,total_line=42,targets=[.2,.8,.5])
        np.testing.assert_allclose(r['achieved_targets'],[.5,.5,.5],atol=1e-7)
        self.assertFalse(r['production_authority'])

    def test_feasible_targets_unchanged(self):
        r=project_targets([-7,7],[35,49],[.4,.6],home_spread=3.5,total_line=42,targets=[.6,.6,.6])
        np.testing.assert_allclose(r['weights'],[.4,.6],atol=1e-8)

    def test_push_tie_mass_and_input_preserved(self):
        args=self.args();before=copy.deepcopy(args);r=project_targets(**args)
        self.assertAlmostEqual(r['weights'][2],.05)
        for k in args: np.testing.assert_equal(args[k],before[k])
        self.assertAlmostEqual(sum(r['weights']),1)

    def test_permutation_invariance(self):
        args=self.args();r=project_targets(**args);order=np.array([4,1,3,0,2])
        for k in ['margin','total','prior']:args[k]=args[k][order]
        perm=project_targets(**args)
        np.testing.assert_allclose(perm['weights'],r['weights'][order],atol=1e-7)

    def test_zero_prior_support_stays_zero(self):
        r=project_targets([-7,0,7],[35,42,49],[.4,0,.6],home_spread=3.5,total_line=42,targets=[.6,.6,.6])
        self.assertEqual(r['weights'][1],0)

    def test_invalid_mass_probabilities_and_physical_support(self):
        for changes in [dict(prior=[.1]*5),dict(targets=[.2,float('nan'),.8]),dict(margin=[-7,-3,1,3,7]),dict(targets=[1.1,.2,.2])]:
            a=self.args();a.update(changes)
            with self.assertRaises(ValueError):project_targets(**a)

    def test_undefined_decisive_target_rejected(self):
        with self.assertRaises(ValueError):
            project_targets([0],[42],[1],home_spread=0,total_line=42,targets=[.5,.5,.5])


class ComparisonTests(unittest.TestCase):
    def rows(self):
        return pd.DataFrame([dict(game_id='a',market='Moneyline',side='Home',line=float('nan'),odds=-110,
                                  result=1,season=2020,week=8,logloss=.5),
                             dict(game_id='b',market='Moneyline',side='Home',line=float('nan'),odds=120,
                                  result=-1,season=2020,week=9,logloss=.8)])

    def test_exact_pairing_and_known_constant_loss_difference(self):
        a=self.rows();b=self.rows();a['logloss']-=.1
        r=compare(a,b,'synthetic',reps=50)
        self.assertAlmostEqual(r['mean_logloss_delta'],-.1)
        np.testing.assert_allclose(r['ci95'],[-.1,-.1],atol=1e-12)

    def test_missing_changed_price_and_duplicate_rejected(self):
        for bad in [self.rows().iloc[:1],pd.concat([self.rows(),self.rows().iloc[:1]]),self.rows().assign(odds=100)]:
            with self.assertRaises(ValueError):paired_rows(self.rows(),bad)

    def test_outcome_and_chronology_mismatch_rejected(self):
        for bad in [self.rows().assign(result=0),self.rows().assign(week=10),self.rows().assign(season=2021)]:
            with self.assertRaises(ValueError):paired_rows(self.rows(),bad)


class LossDecompositionTests(unittest.TestCase):
    def test_win_and_loss_chain_rule(self):
        for result,observed in [(1,.55),(-1,.4)]:
            r=loss_components([.55,.05,.4],result)
            self.assertAlmostEqual(r['full_loss'],-np.log(observed))
            self.assertAlmostEqual(r['push_gate_loss'],-np.log(.95))
            self.assertAlmostEqual(r['floor_correction'],0)

    def test_push_is_only_gate_loss(self):
        r=loss_components([.55,.05,.4],0)
        self.assertAlmostEqual(r['push_gate_loss'],-np.log(.05))
        self.assertEqual(r['decisive_loss_contribution'],0)

    def test_joint_floor_requires_explicit_correction(self):
        r=loss_components([0,.1,.9],1)
        self.assertTrue(r['joint_floor_applied'])
        self.assertAlmostEqual(r['floor_correction'],np.log(.9))
        self.assertAlmostEqual(r['full_loss'],sum(r[k] for k in ['push_gate_loss','decisive_loss_contribution','floor_correction']))

    def test_undefined_decisive_event_is_finite_and_reconciled(self):
        r=loss_components([0,1,0],1)
        self.assertTrue(np.isfinite(list(r.values())).all())
        self.assertAlmostEqual(r['full_loss'],r['push_gate_loss']+r['decisive_loss_contribution']+r['floor_correction'])

    def test_zero_push_mass_and_invalid_vectors(self):
        self.assertEqual(loss_components([.5,0,.5],1)['push_gate_loss'],0)
        for bad in [[.5,.2,.5],[float('nan'),0,1],[-.1,.1,1]]:
            with self.assertRaises(ValueError):loss_components(bad,1)


class PushCalibrationTests(unittest.TestCase):
    def test_line_eligibility_and_unsupported_lines(self):
        self.assertEqual(line_population('Spread',-3),'integer')
        self.assertEqual(line_population('Total',44.5),'half_point')
        self.assertEqual(line_population('Moneyline',float('nan')),'moneyline')
        for value in [3.25,float('nan'),float('inf')]:
            with self.assertRaises(ValueError):line_population('Spread',value)

    def test_wilson_boundary_intervals(self):
        lo,hi=wilson(0,10);self.assertAlmostEqual(lo,0);self.assertGreater(hi,0)
        lo,hi=wilson(10,10);self.assertAlmostEqual(hi,1);self.assertLess(lo,1)
        with self.assertRaises(ValueError):wilson(2,1)

    def test_binary_scores_known_values_and_refund_floor(self):
        b,l=binary_scores([.25,.75],[0,1])
        np.testing.assert_allclose(b,[.0625,.0625]);np.testing.assert_allclose(l,[-np.log(.75)]*2)
        self.assertAlmostEqual(binary_scores([0],[1])[1][0],-np.log(1e-9))
        with self.assertRaises(ValueError):binary_scores([1.1],[0])

    def training(self):
        return pd.DataFrame([dict(season=2018,market_margin=3,market_total=40,actual_margin=3,actual_total=40),
                             dict(season=2019,market_margin=3.5,market_total=40.5,actual_margin=0,actual_total=41),
                             dict(season=2020,market_margin=7,market_total=45,actual_margin=7,actual_total=45)])

    def test_reference_uses_only_prior_integer_eligible_games(self):
        r=training_reference(self.training(),2020,'Spread')
        self.assertEqual(r['training_games'],1);self.assertEqual(r['training_refunds'],1)
        self.assertAlmostEqual(r['probability'],.75)

    def test_future_outcome_mutation_cannot_change_reference(self):
        d=self.training();before=training_reference(d,2020,'Total')
        d.loc[d.season>=2020,'actual_total']=999
        self.assertEqual(before,training_reference(d,2020,'Total'))

    def test_moneyline_reference_includes_all_prior_lines(self):
        r=training_reference(self.training(),2020,'Moneyline')
        self.assertEqual(r['training_games'],2);self.assertEqual(r['training_refunds'],1)
        with self.assertRaises(ValueError):training_reference(self.training(),2018,'Moneyline')


if __name__=='__main__': unittest.main()
