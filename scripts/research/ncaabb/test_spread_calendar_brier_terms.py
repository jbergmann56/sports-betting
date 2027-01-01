"""Synthetic direction, sign, symmetry and calendar checks for M9a."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_brier_terms as m


class BrierTermTests(unittest.TestCase):
    def setUp(self):
        self.z = pd.DataFrame(dict(v4=[.7, .7, .6, .3, .3], broader=[.6, .55, .7, .4, .2],
                                   y=[1, 0, 1, 0, 1], week=[1, 1, 1, 2, 2],
                                   reduced=[True, True, False, True, False]))
        self.grid = pd.Index([1, 2, 3])

    def test_signs(self):
        a = m.terms(self.z)
        m.check(a.linear, [.06, -.21, -.08, .06, .14])
        m.check(a.squared, [.01, .0225, .01, .01, .01])

    def test_complement(self):
        z = self.z
        m.check(m.terms(z), m.terms(z.assign(v4=1-z.v4, broader=1-z.broader, y=1-z.y)))

    def test_common_mass(self):
        w = m.blocks(self.z, self.grid)
        m.check(w.mass, [2/3, .5, 0])
        a = m.estimates(w, np.array([[2, 1, 0], [0, 1, 2]]))
        m.check(a["contrast", "linear"], [(4/3*.005-.5*.08)/(4/3+.5), -.08])

    def test_invalid_games(self):
        for z in (self.z.assign(y=2), self.z.assign(v4=.5), self.z.assign(broader=0),
                  self.z.assign(broader=self.z.v4), self.z.assign(reduced=~self.z.reduced)):
            with self.assertRaises(ValueError):
                m.terms(z)

    def test_one_sided(self):
        with self.assertRaises(ValueError):
            m.blocks(self.z.iloc[:-1], self.grid)

    def test_empty_draw(self):
        with self.assertRaises(ValueError):
            m.estimates(m.blocks(self.z, self.grid), np.array([[0, 0, 3]]))
