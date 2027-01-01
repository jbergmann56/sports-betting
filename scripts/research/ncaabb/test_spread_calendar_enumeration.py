"""Small ordered resamples verify the pooled count enumeration and tail bounds."""
from itertools import product
import unittest

import numpy as np

from scripts.research.ncaabb import spread_calendar_enumeration as m


class EnumerationTest(unittest.TestCase):
    def test_ordered_draws(self):
        mass = np.array([1., 2., 0., 1., 0.])
        x = m.STEP*np.array([[3.1234, -1.111], [-1.876, 2.123], [0, 0], [8.51, 3.13], [0, 0]])
        a, miss, states = m.distribution(mass, x)
        self.assertEqual(states, 55)
        self.assertAlmostEqual(miss, (2/5)**5)
        ordered = np.array(list(product(range(5), repeat=5)))
        den = mass[ordered].sum(1)
        good = den > 0
        sums = (mass[:, None]*x)[ordered].sum(1)
        z = sums[good]/den[good, None]
        for col in range(2):
            idx, counts = np.unique(np.floor(z[:, col]/m.STEP).astype(int), return_counts=True)
            np.testing.assert_allclose(a[col, idx+m.LIMIT], counts/5**5, rtol=0, atol=1e-12)
        r = m.bounds(a[0], a[1], 1-(1-miss)**2)
        actual = (z[:, 0, None] <= z[:, 1]).mean()
        self.assertLessEqual(r["conditional_low"], actual)
        self.assertGreaterEqual(r["conditional_high"], actual)

    def test_adjacent_is_ambiguous(self):
        x = np.array([0., 1., 0.])
        r = m.bounds(x, x[::-1], 0.)
        self.assertEqual((r["worst_low"], r["worst_high"]), (0., 1.))
        r = m.bounds(x, np.roll(x, 1), 0.)
        self.assertEqual(r["conditional_low"], 0.)

    def test_separation_and_missing(self):
        a, b = np.array([.8, 0., 0.]), np.array([0., 0., .5])
        self.assertAlmostEqual(m.bounds(a, b, .6)["worst_low"], .4)
        self.assertAlmostEqual(m.bounds(b, a, .6)["worst_high"], .6)

    def test_invalid_calendar(self):
        for mass in ([1, -1, 2], [1, 0, 0], [1, np.nan, 1]):
            with self.assertRaises(ValueError):
                m.distribution(np.array(mass), np.zeros((3, 2)))

    def test_no_empty_positions(self):
        a, miss, _ = m.distribution(np.ones(3), np.ones((3, 1))*.01112345)
        self.assertEqual(miss, 0.)
        self.assertAlmostEqual(a.max(), 1.)
