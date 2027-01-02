"""Synthetic checks for the M7h contrasts."""
import unittest

import numpy as np

from scripts.research.ncaabb.spread_calendar_season_shift import contrast


class SeasonShift(unittest.TestCase):
    def setUp(self):
        self.x = np.array([5., 6., 4., 5., 4., 7.])
        self.y = np.array([1., 2., 1., 0., 2., -1.])

    def test_single_deletions_and_direct_draws(self):
        row, checks = contrast(self.x, self.y, 2)
        np.testing.assert_array_equal(checks, [3., 6., 3., 6.])
        self.assertEqual(row["shift"], 4.)
        self.assertEqual(row["nonpositive"], 0)
        self.assertAlmostEqual(row["low"], 3.05)
        self.assertAlmostEqual(row["high_adj"], 4.975)
        self.assertTrue(row["supported"])

    def test_reverse(self):
        row, checks = contrast(self.y, self.x, 2)
        self.assertTrue(row["supported"])
        self.assertLess(row["high_adj"], 0.)
        np.testing.assert_array_equal(checks, [-3., -6., -3., -6.])

    def test_adjusted_must_exclude_zero(self):
        x = np.r_[1., -np.ones(2), np.ones(98), 1., 1.]
        row, _ = contrast(x, np.zeros_like(x), 2)
        self.assertGreater(row["low"], 0.)
        self.assertLess(row["low_adj"], 0.)
        self.assertFalse(row["supported"])

    def test_one_neutral_deletion_fails(self):
        self.x[-1] = self.y[0]
        row, _ = contrast(self.x, self.y, 2)
        self.assertEqual(row["same_sign"], 3)
        self.assertFalse(row["supported"])

    def test_incomplete_support(self):
        for i in (0, 1, -1):
            z = self.y.copy()
            z[i] = np.nan
            with self.assertRaises((AssertionError, ValueError)):
                contrast(self.x, z, 2)

    def test_misaligned_samples(self):
        with self.assertRaises((AssertionError, ValueError)):
            contrast(self.x, self.y[:-1], 2)
