"""Synthetic tests of M8i inclusion-exclusion and fixed denominators."""
import unittest

import numpy as np

from scripts.research.ncaabb.spread_calendar_joint import remove


class JointTests(unittest.TestCase):
    def setUp(self):
        self.v = np.array([[2., 3.], [1., -1.]])
        self.c = np.array([[3, 5], [4, 2]])
        self.m = np.array([3., 2.])
        self.f = np.array([[1, 1], [2, 0], [0, 2]])

    def run_case(self):
        return remove(self.v, self.c, self.m, self.f, 0, 0)

    def test_overlap_once(self):
        x = self.run_case()
        self.assertEqual((x["removed"], x["overlap"], x["remaining"]), (12, 3, 2))
        self.assertAlmostEqual(x["intersection"], .4)

    def test_joint_only_reversal(self):
        self.v[1, 0] = 2.
        x = self.run_case()
        self.assertTrue(x["reversal"])
        self.assertGreater(x["full"], max(x["week_term"], x["profile_term"]))
        self.assertAlmostEqual(x["remainder"], -.2)

    def test_disjoint(self):
        self.c[0, 0] = self.v[0, 0] = 0
        x = self.run_case()
        self.assertEqual(x["overlap"], 0)
        self.assertAlmostEqual(x["remainder"], -.2)

    def test_repeated_weeks(self):
        x = self.run_case()
        np.testing.assert_allclose([x["low"], x["high"]], [-.4875, -.0125])

    def test_missing_games(self):
        self.c[0, 0] = 0
        with self.assertRaises(ValueError):
            self.run_case()

    def test_empty_draw(self):
        self.f[1] = 0
        with self.assertRaises(ValueError):
            self.run_case()
