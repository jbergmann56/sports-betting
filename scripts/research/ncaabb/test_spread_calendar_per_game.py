"""Synthetic M7e accounting and inclusion tests."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_calendar_per_game import split, weekly


class ConditionalLoss(unittest.TestCase):
    def result(self, n, t, a, dt, da):
        return split(*[np.array([v]) for v in (n, t, a, dt, da)]).iloc[0]

    def test_equal_counts(self):
        r = self.result(10, 3, 3, -3, 6)
        self.assertAlmostEqual(r.per_game, -3)
        self.assertAlmostEqual(r.imbalance, 0)
        self.assertAlmostEqual(r.equal, -.9)

    def test_equal_averages(self):
        r = self.result(10, 6, 1, -3, -.5)
        self.assertAlmostEqual(r.equal, 0)
        self.assertAlmostEqual(r.imbalance, -.25)

    def test_reversal(self):
        r = self.result(10, 8, 1, -2, -.5)
        self.assertGreater(r.per_game, 0)
        self.assertLess(r.population, 0)

    def test_invalid_support(self):
        for counts in [(5, 0, 1), (5, 1, 0), (5, 4, 2)]:
            with self.assertRaises((AssertionError, ValueError)):
                self.result(*counts, 0, 0)

    def test_denominator(self):
        grid = pd.date_range("2024-01-01", periods=2, freq="W-MON")
        g = pd.DataFrame(dict(week=grid[0], v4=[.7,.3,.7,.5,.6], broader=[.6,.2,.4,.6,.6], y=0))
        w = weekly(g, grid)
        self.assertEqual(w.n.tolist(), [5, 0])
        self.assertEqual((w.nt.sum(), w.na.sum()), (1, 1))
        self.assertAlmostEqual(w.brier_t.sum(), .36-.49)
        self.assertAlmostEqual(w.log_a.sum(), np.log(.7/.8))

    def test_duplicate(self):
        g = pd.DataFrame(dict(week=[1, 1]), index=[1, 1])
        with self.assertRaises((AssertionError, ValueError)):
            weekly(g, pd.Index([1]))
