"""Synthetic M8h checks, independent of the historical archive."""
import unittest

import numpy as np

from scripts.research.ncaabb.spread_calendar_influence import influence


class InfluenceTests(unittest.TestCase):
    def setUp(self):
        self.n = np.array([[3., -1.], [-1., 0.], [0., 0.]])
        self.m = np.array([2., 1., 0.])
        self.f = np.array([[1, 1, 1], [2, 0, 1]])

    def test_reversal(self):
        full, c, left = influence(self.n, self.m, self.f)
        np.testing.assert_allclose(full, [1/3, 1])
        np.testing.assert_allclose(c[:, 0], [2/3, 1.5])
        np.testing.assert_allclose(left[:, 0], [-1/3, -.5])

    def test_fixed_week_denominator(self):
        _, _, left = influence(np.diag(self.n.sum(axis=1)), self.m, self.f)
        np.testing.assert_allclose(left[0], [-1/3, 2/3, 1/3])

    def test_zero_mass(self):
        with self.assertRaises(ValueError):
            influence(self.n, self.m, np.array([[0, 0, 3]]))

    def test_unweighted_observation(self):
        self.n[2, 0] = 1
        with self.assertRaises(ValueError):
            influence(self.n, self.m, self.f)

    def test_invalid_counts(self):
        with self.assertRaises(ValueError):
            influence(self.n, self.m, -self.f)

    def test_nonfinite(self):
        self.n[0, 1] = np.nan
        with self.assertRaises(ValueError):
            influence(self.n, self.m, self.f)
