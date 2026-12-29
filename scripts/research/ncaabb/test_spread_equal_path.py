"""Synthetic M6h identities and invalid-support tests."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_path as path


class PathTests(unittest.TestCase):
    def setUp(self):
        self.g = pd.DataFrame(dict(week=[1, 1, 2], y=[1, 0, 1], v4=[.7, .3, .8]))
        self.grid = pd.Index([1, 2, 3])
        self.mult = np.array([[1, 1, 1], [2, 1, 0], [0, 1, 0]])

    def calc(self):
        return path.paths(self.g, self.grid, self.mult)

    def test_direct(self):
        for weights, row in zip(self.mult, self.calc()):
            g = self.g.loc[self.g.index.repeat(weights[self.g.week-1])]
            for t in (0., .1, .5, .9, 1.):
                p = .5+t*(g.v4-.5)
                self.assertAlmostEqual(((p-g.y)**2).mean()-.25, t*row[0]+t*t*row[3])
                log = -np.log(np.where(g.y, p, 1-p)).mean()-np.log(2)
                self.assertLessEqual(log, t*row[8]+1e-12)
                self.assertGreaterEqual(log, t*row[4]-1e-12)
                if t in (.5, 1.):
                    self.assertAlmostEqual(log, row[7 if t == .5 else 8])

    def test_constant(self):
        self.g.v4 = .5
        np.testing.assert_allclose(self.calc(), 0.)

    def test_adverse_direction(self):
        self.g.y = 1-self.g.y
        self.assertTrue((self.calc()[:, [0, 4, 5, 6, 7, 8]] > 0).all())

    def test_within_and_mean(self):
        row = self.calc()[0]
        self.assertAlmostEqual(row[1], -.4/3)
        self.assertAlmostEqual(row[2], -.3/3)
        self.assertAlmostEqual(self.calc()[2, 1], 0.)

    def test_no_support(self):
        self.mult[1] = [0, 0, 3]
        with self.assertRaises(ValueError):
            self.calc()

    def test_boundaries(self):
        for col, value in (("y", .5), ("v4", 1.), ("v4", 0.), ("v4", np.nan)):
            with self.subTest(col=col, value=value), self.assertRaises(ValueError):
                path.paths(self.g.assign(**{col: value}), self.grid, self.mult)
