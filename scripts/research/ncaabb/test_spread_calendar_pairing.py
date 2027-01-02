"""Synthetic comparisons with an explicitly materialized Cartesian product."""
import unittest

import numpy as np

from scripts.research.ncaabb import spread_calendar_pairing as m


class Pairing(unittest.TestCase):
    def compare(self, x, y, batch):
        result = m.product(x, y, batch)
        full = np.subtract.outer(x, y).ravel()
        self.assertEqual(result["pairs"], len(full))
        self.assertEqual(result["nonpositive"], (full <= 0).sum())
        np.testing.assert_allclose([result[k] for k in m.BOUNDS],
                                   np.quantile(full, [.0125, .025, .975, .9875]),
                                   rtol=0, atol=1e-12)

    def test_ties(self):
        self.compare([1, 1, 2, 2]*11, [1, 1, 2]*23, 3)

    def test_uneven_chunks(self):
        rng = np.random.default_rng(33)
        for step in [1, 9, 17, 100]:
            self.compare(rng.normal(size=97), rng.normal(size=73), step)

    def test_tiny(self):
        for n in range(1, 7):
            self.compare(np.arange(n), [1.], 1)

    def test_all_pairs_not_diagonal(self):
        self.assertEqual(m.product([0, 1], [0, 1])["fraction"], .75)

    def test_permutation(self):
        x, y = np.arange(43), np.arange(87)
        self.assertEqual(m.product(x, y), m.product(x[::-1], y, 4))

    def test_unsupported(self):
        for invalid in ([], [0, np.nan], [np.inf], [[1]]):
            with self.assertRaises((AssertionError, ValueError)):
                m.product(invalid, [0])

    def test_mc_se_includes_ties(self):
        x, y = [0, 1, 4, 4], [0, 2, 4]
        mask = np.subtract.outer(x, y) <= 0
        n, se = m.precision(x, y)
        self.assertEqual(n, mask.sum())
        self.assertAlmostEqual(se**2, sum(mask.mean(axis=i).var(ddof=1)/mask.shape[1-i]
                                          for i in (0, 1)))
