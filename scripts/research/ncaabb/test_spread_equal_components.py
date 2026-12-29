"""Synthetic checks for M6a and the two M6b contrasts."""
import unittest

import numpy as np

from scripts.research.ncaabb.spread_equal_components import components


class EqualComponentsTests(unittest.TestCase):
    def split(self, p, y):
        x = np.asarray(p)-.5
        z = np.asarray(y)-.5
        raw = np.array([[len(x), x.sum(), z.sum(), x@x, x@z, (x-z)@(x-z)]])
        return components(raw)[0]

    def test_neutral(self):
        np.testing.assert_allclose(self.split([.5, .5], [0, 1]), 0)

    def test_perfect(self):
        np.testing.assert_allclose(self.split([0, 1], [0, 1]),
                                   [.25, 0, 0, -.5, .25, -.5, -.75, -.75, -.25])

    def test_reversed(self):
        np.testing.assert_allclose(self.split([0, 1], [1, 0]),
                                   [.25, 0, 0, .5, .25, .5, .25, .25, .75])

    def test_constant_and_imbalanced(self):
        np.testing.assert_allclose(self.split([.75, .75], [1, 1]),
                                   [0, .0625, -.25, 0, .0625, -.25, -.3125, 0, -.1875])

    def test_unsupported(self):
        with self.assertRaises(ValueError):
            components(np.zeros((1, 6)))
