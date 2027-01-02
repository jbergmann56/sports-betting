"""Synthetic checks for same-side attribution."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_confidence as c


class ConfidenceTests(unittest.TestCase):
    def setUp(self):
        self.g = pd.DataFrame(dict(week=[1, 1, 2, 2, 2, 2, 2, 2], y=[1, 0, 0, 1, 1, 1, 0, 0],
                                   v4=[.7, .4, .3, .6, .5, .9, .6, .6],
                                   broader=[.6, .3, .4, .7, .6, .5, .4, .6],
                                   changed=[True]*7+[False]))
        self.grid = pd.Index([1, 2, 3])
        self.mult = np.array([[1, 1, 1], [2, 1, 0], [0, 1, 2]])

    def test_both_sides_and_exclusions(self):
        near, far = c.masks(self.g)
        self.assertEqual(list(self.g.index[near]), [0, 2])
        self.assertEqual(list(self.g.index[far]), [1, 3])

    def test_support(self):
        near, far = c.support(self.g, "test")
        self.assertEqual((near["correct"], far["correct"]), (2, 2))
        self.assertAlmostEqual(near["broader_confidence"], .6)
        self.assertAlmostEqual(far["broader_confidence"], .7)

    def test_direct(self):
        near, far, delta, total = c.split(self.g, self.grid, self.mult)
        self.assertAlmostEqual(near[1, 4], 3*(.4**2-.3**2)/10)
        self.assertAlmostEqual(far[1, 4], -near[1, 4])
        self.assertAlmostEqual(delta[1, 5], 6*np.log(.7/.6)/10)
        self.assertAlmostEqual(total[1, 4], 0.)

    def test_swap(self):
        old = c.split(self.g, self.grid, self.mult)
        rev = c.split(self.g.rename(columns={"v4": "broader", "broader": "v4"}),
                      self.grid, self.mult)
        c.match(old[0], -rev[1])
        c.match(old[2], rev[2])

    def test_empty_categories(self):
        g = self.g.assign(broader=self.g.v4, changed=False)
        c.match(c.split(g, self.grid, self.mult), 0.)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            c.masks(self.g.assign(broader=np.nan))
        with self.assertRaises(ValueError):
            c.split(self.g, self.grid, np.array([[0, 0, 2]]))
