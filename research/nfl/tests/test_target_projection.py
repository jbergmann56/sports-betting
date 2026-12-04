import copy
import unittest
import numpy as np
from research.nfl.target_projection import project_targets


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


if __name__=='__main__': unittest.main()
