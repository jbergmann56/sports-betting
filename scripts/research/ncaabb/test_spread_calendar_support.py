"""Synthetic checks for marginal versus joint support."""
import unittest

import numpy as np

from scripts.research.ncaabb.spread_calendar_support import distances


class Support(unittest.TestCase):
    def setUp(self):
        self.t = np.array([[0., 0.]])

    def test_distinct_marginal_matches(self):
        r = distances(self.t, np.array([[0., 2.], [3., 0.], [2., 2.]]), 1.)
        self.assertEqual((r["start_only"], r["move_only"], r["neither"], r["both"]), (1, 1, 1, 0))
        self.assertEqual((r["move_if_start"], r["start_if_move"], r["closest"]), (2., 3., 2.))

    def test_inclusive_distance_not_shared_bin(self):
        r = distances(self.t, np.array([[1., 1.]]), 1.)
        self.assertEqual((r["peers"], r["both"], r["fixed"], r["shifted"]), (2, 1, 0, 0))

    def test_reuse(self):
        r = distances(self.t, np.zeros((4, 2)), .5)
        self.assertEqual((r["possible"], r["both"], r["peers"], r["fixed"]), (4, 4, 5, 5))

    def test_missing_minimum(self):
        r = distances(self.t, np.array([[0., 3.]]), .25)
        self.assertTrue(np.isnan(r["start_if_move"]))
        self.assertEqual(r["move_if_start"], 3.)

    def test_breakpoint(self):
        r = distances(np.array([[.49, .3]]), np.array([[.5, .3]]), .5)
        self.assertEqual((r["fixed"], r["shifted"]), (0, 2))

    def test_invalid(self):
        for a in (np.empty((0, 2)), np.array([[0., np.nan]])):
            with self.assertRaises((ValueError, AssertionError)):
                distances(self.t, a, 1.)
