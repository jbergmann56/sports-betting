"""Synthetic checks for M9d contribution signs, denominators and support."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_outcome_cov as m


class OutcomeCovTests(unittest.TestCase):
    def setUp(self):
        self.z = pd.DataFrame(dict(v4=[.8, .2, .8, .2, .8, .8],
                                   broader=[.7, .4, .85, .1, .7, .85],
                                   reduced=[True, True, False, False, True, False],
                                   week=[1, 1, 1, 1, 2, 2], y=[1, 1, 0, 0, 1, 1]))
        self.grid = pd.Index([1, 2, 3])

    def test_population_covariance_and_sign(self):
        w = m.blocks(self.z, self.grid)
        m.check(w.covariance_t, [-.05, 0, 0])
        m.check(w.covariance_a, [-.025, 0, 0])
        m.check(w.means_t, [0, .1, 0])
        m.check(w.means_a, [0, -.05, 0])

    def test_complement(self):
        z = self.z
        other = z.assign(v4=1-z.v4, broader=1-z.broader, y=1-z.y)
        m.check(m.blocks(z, self.grid), m.blocks(other, self.grid))

    def test_constant_distance(self):
        z = self.z.assign(v4=.75, broader=[.625, .625, .875, .875, .625, .875],
                          y=[0, 1, 1, 0, 1, 1])
        w = m.blocks(z, self.grid)
        self.assertTrue((w[["covariance_t", "covariance_a"]] == 0).all().all())

    def test_nonzero_means_and_covariance(self):
        g = self.z.iloc[[0, 1, 0]]
        a = m.components(g, 1)
        m.check(a["means"], .4/9)
        m.check(a["covariance"], -.4/9)

    def test_repeated_draws(self):
        w = m.blocks(self.z, self.grid)
        v = m.estimates(w, np.array([[1, 2, 4], [2, 0, 1]]))
        m.check(v["contrast", "means"], [.075, 0])
        m.check(v["contrast", "covariance"], [-.0125, -.025])

    def test_missing_support(self):
        with self.assertRaises(ValueError):
            m.blocks(self.z.iloc[:-1], self.grid)
        with self.assertRaises(ValueError):
            m.estimates(m.blocks(self.z, self.grid), np.array([[0, 0, 1]]))

    def test_corrupt_week(self):
        w = m.blocks(self.z, self.grid)
        w.loc[1, "means_a"] += .01
        with self.assertRaises(AssertionError):
            m.estimates(w, np.ones((1, 3)))
