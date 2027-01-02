"""Synthetic checks for M6i comparisons on the same games."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_broad_path as bp


class BroadTests(unittest.TestCase):
    def setUp(self):
        self.g = pd.DataFrame(dict(week=[1, 1, 2, 2, 2], y=[1, 0, 0, 1, 1],
                                   v4=[.6, .3, .8, .4, .3], broader=[.55, .45, .4, .6, .7]))
        self.g["changed"] = True
        self.grid = pd.Index([1, 2, 3])
        self.mult = np.array([[1, 1, 1], [2, 1, 0], [1, 0, 2]])

    def run_pair(self):
        curves, moments = bp.paired(self.g, self.grid, self.mult)
        bp.check_contrast(curves, moments)
        return curves

    def test_same_predictions(self):
        self.g.broader = self.g.v4
        self.g["changed"] = False
        np.testing.assert_array_equal(self.run_pair()[1], 0.)

    def test_switch_labels(self):
        initial = self.run_pair()
        self.g = self.g.rename(columns={"v4": "broader", "broader": "v4"})
        reverse = self.run_pair()
        np.testing.assert_allclose(initial[1], -reverse[1])
        np.testing.assert_allclose(initial[0]-initial[1], reverse[0], rtol=0, atol=1e-12)

    def test_direct_losses(self):
        changes = self.run_pair()[1]
        for weights, row in zip(self.mult, changes):
            h = self.g.loc[self.g.index.repeat(weights[self.g.week-1])]
            for t in (.1, .5, .9, 1.):
                p = .5+t*(h.broader-.5)
                q = .5+t*(h.v4-.5)
                self.assertAlmostEqual(((p-h.y)**2-(q-h.y)**2).mean(), t*row[0]+t*t*row[3])
                if t in (.5, 1.):
                    ll = np.log(np.where(h.y, q/p, (1-q)/(1-p))).mean()
                    self.assertAlmostEqual(ll, row[7 if t == .5 else 8])

    def test_missing_week(self):
        self.mult[0] = [0, 0, 3]
        with self.assertRaises(ValueError):
            self.run_pair()

    def test_invalid_probability(self):
        self.g.loc[0, "broader"] = 1
        with self.assertRaises(ValueError):
            self.run_pair()

    def test_wrong_moments(self):
        curves, moments = bp.paired(self.g, self.grid, self.mult)
        curves[1, 0, 1] += .002
        with self.assertRaises((AssertionError, ValueError)):
            bp.check_contrast(curves, moments)
