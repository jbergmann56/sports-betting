"""Synthetic checks for M9b log loss components."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_log_terms as m


class LogTermTests(unittest.TestCase):
    def setUp(self):
        self.z = pd.DataFrame(dict(v4=[.75, .75, .3, .3], broader=[.6, .9, .4, .2],
                                   y=[1, 0, 0, 1], week=[1, 1, 2, 2],
                                   reduced=[True, False, True, False]))
        self.grid = pd.Index([1, 2, 3])

    def test_exact(self):
        a = m.terms(self.z)
        m.brier.check(a.linear, [.2, .6, 1/7, 1/3])
        m.brier.check(a.total, np.log([1.25, 2.5, 7/6, 1.5]))
        self.assertTrue(a.remainder.gt(0).all())

    def test_complement(self):
        z = self.z
        m.brier.check(m.terms(z), m.terms(z.assign(v4=1-z.v4, broader=1-z.broader, y=1-z.y)))

    def test_tiny_improvement(self):
        z = self.z.iloc[[0]].assign(v4=.75, broader=.75-1e-8, y=0)
        a = m.terms(z)
        self.assertLess(a.total.iloc[0], 0)
        self.assertAlmostEqual(a.remainder.iloc[0]/8e-16, 1., places=6)

    def test_draws(self):
        w = m.blocks(self.z, self.grid)
        x = m.estimates(w, np.array([[2, 1, 0], [0, 1, 2]]))
        m.brier.check(x["contrast", "linear"], [(-.8+1/7-1/3)/3, 1/7-1/3])

    def test_invalid_inputs(self):
        for bad in [self.z.assign(v4=0), self.z.assign(broader=1), self.z.assign(y=np.nan),
                    self.z.assign(reduced=~self.z.reduced)]:
            with self.assertRaises(ValueError):
                m.terms(bad)

    def test_empty_draw(self):
        with self.assertRaises(ValueError):
            m.estimates(m.blocks(self.z, self.grid), np.array([[0, 0, 3]]))
