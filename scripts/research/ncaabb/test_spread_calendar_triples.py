"""Synthetic and historical checks for M10d."""
from itertools import product
from unittest import TestCase

import numpy as np

from scripts.research.ncaabb import spread_calendar_triples as t


class Synthetic(TestCase):
    def test_wrap_and_balance(self):
        starts = np.tile(np.arange(21)[:, None], (1, 7))
        ix = t.expand(starts)
        np.testing.assert_array_equal(ix[-1], np.tile([20, 0, 1], 7))
        np.testing.assert_array_equal(np.bincount(ix.ravel()), np.full(21, 21))

    def test_bad_starts(self):
        for x in (np.zeros((1, 7)), np.zeros((2, 6), int), np.full((1, 7), -1),
                  np.full((1, 7), 21)):
            with self.assertRaises(ValueError):
                t.expand(x)

    def test_compression_against_ordered_pairs(self):
        m = np.zeros(21)
        m[[1, 5, 6, 20]] = [1, 2, 5, 3]
        d = np.arange(21.)[:, None]
        a, w, empty = t.distribution(m, d, 2)
        brute = []
        for i, j in product(range(21), repeat=2):
            ix = [(s+k) % 21 for s in (i, j) for k in range(3)]
            if m[ix].sum():
                brute.append(np.average(d[ix, 0], weights=m[ix]))
        self.assertEqual(empty, 441-len(brute))
        np.testing.assert_allclose(np.sort(np.repeat(a[:, 0], w)), sorted(brute))

    def test_ties_missing_and_large_counts(self):
        n = 21**7
        make = lambda v: (np.array([[v]]), np.array([n-1]), 1)
        rates = t.tails(make(1), make(1), 0)
        self.assertEqual(rates['adverse_low'], (2*n-1)/(n*n))
        self.assertEqual(rates['adverse_high'], 1)
        self.assertEqual(t.tails(make(0), make(1), 0)['adverse_low'], 1)


class Historical(TestCase):
    def test_repeat_and_independent_weighting(self):
        results = t.analyze()
        path = t.pairs.ROOT/'2027-01-02-ncaabb-01-triples.csv'
        self.assertEqual(results.to_csv(index=False), path.read_text())
        rng = np.random.default_rng(20270101)
        frame, _ = t.pairs.inputs()
        draws = {}
        for y, w in frame.groupby('year'):
            starts = rng.integers(21, size=(500000, 7))

            def sample(x):
                block = np.convolve(np.r_[x, x[:2]], np.ones(3), mode='valid')
                return block[starts].sum(axis=1)

            m = w.mass.to_numpy()
            den = sample(m)
            for score in t.pairs.SCORES:
                draws[y, score] = sample(m*w[score].to_numpy())/np.where(den, den, np.nan)
        for r in results.itertuples():
            x = draws[r.year, r.score].copy()
            if r.base != 'season':
                x -= draws[r.base, r.score]
                self.assertEqual((x <= 0).sum(), r.nonpositive)
                self.assertEqual(r.passes, r.adverse_high < .0125)
                self.assertEqual(r.passes, r.adverse_low < .0125)
            self.assertEqual(np.isnan(x).sum(), r.missing)
            q = (1-r.coverage)/2
            np.testing.assert_allclose(np.nanquantile(x, [q, 1-q]), [r.low, r.high],
                                       atol=1e-12, rtol=0)
