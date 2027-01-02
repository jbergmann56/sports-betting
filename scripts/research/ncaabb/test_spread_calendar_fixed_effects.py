"""M7g synthetic checks, including the case of a sparse weekly cell."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_fixed_effects as m


class FixedEffects(unittest.TestCase):
    def setUp(self):
        self.w = pd.DataFrame(dict(week=[1, 2, 3], nt=[9, 5, 0], na=[1, 5, 1],
                                   brier_t=[9., 0., 0.], brier_a=[0., 0., 0.]))
        self.freq = np.array([[1, 1, 1], [0, 0, 1], [2, 1, 0]])

    def test_sparse(self):
        estimates = m.slope(self.w, self.freq, "brier")
        self.assertAlmostEqual(estimates[0], .9/3.4)
        self.assertAlmostEqual(estimates[2], 1.8/4.3)
        self.assertTrue(np.isnan(estimates[1]))

    def test_individual(self):
        t, a = m.concentration(self.w)
        self.assertEqual(a["games"], 6)
        self.assertAlmostEqual(a["max_weight"], .9/3.4)
        self.assertAlmostEqual(t["effective_n"], 3.4**2/(9*.1**2+5*.5**2))

    def test_constant_difference(self):
        values = m.slope(self.w.assign(brier_t=self.w.nt*.1), self.freq, "brier")
        np.testing.assert_allclose(values[[0, 2]], .1)

    def test_invalid_counts(self):
        for n in [-1, .5, 0]:
            with self.assertRaises((AssertionError, ValueError)):
                m.weights(self.w.assign(nt=n))

    def test_game_regression(self):
        g = pd.DataFrame(dict(v4=[.8,.6,.8,.7,.6,.5,.6],
                              broader=[.7,.7,.7,.6,.7,.6,.4],
                              y=[0,0,1,1,1,1,1], week=[1,1,2,2,2,2,2]))
        w = pd.DataFrame(dict(week=[1,2], nt=[1,2], na=[1,1]))
        r = m.regression(g, pd.Index([1,2]), np.array([[1,1],[1,0],[0,1]]), "brier", w)
        self.assertAlmostEqual(r[1], -.15-.13)
        self.assertAlmostEqual(r[2], (.05+.07)/2+.07)
        self.assertAlmostEqual(r[0], (3*r[1]+4*r[2])/7)

    def test_no_shared_weeks(self):
        with self.assertRaises((AssertionError, ValueError)):
            m.weights(self.w.assign(na=[0,0,1]))
