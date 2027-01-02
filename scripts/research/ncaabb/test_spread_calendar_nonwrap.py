"""Independent nonwrapping draw totals and small-grid quantile tests."""
from unittest import TestCase

import numpy as np

from scripts.research.ncaabb import spread_calendar_nonwrap as nw


class Synthetic(TestCase):
    def test_endpoints(self):
        starts = np.array([[0, 19]*5 + [20]])
        self.assertEqual(nw.indices(starts).tolist(), [[0, 1, 19, 20]*5+[20]])

    def test_invalid(self):
        for starts in ([[20]*11], [[0]*10+[21]], [[-1]*11], [[1]*10], [[.1]*11]):
            with self.assertRaises(ValueError):
                nw.indices(np.array(starts))
        with self.assertRaises(ValueError):
            nw.quantile(np.zeros(3, dtype=int), 250)

    def test_order_statistics(self):
        a = np.array([2, 0, 3, 1, 4])
        b = np.array([1, 0, 1, 2, 0])
        x, y = [np.repeat(np.arange(-2, 3), h) for h in (a, b)]
        for base, data in ((None, x), (b, np.subtract.outer(x, y).ravel())):
            for q in (125, 250, 1000, 5000, 9750, 9875):
                j = (q*len(data)-1)//10000
                self.assertEqual(nw.quantile(a, q, base), sorted(data)[j])

    def test_integer_product(self):
        x = np.array([0, 0, 215040000000000], dtype=np.int64)
        self.assertEqual(nw.quantile(x, 125, x[::-1]), 2)
        self.assertEqual(nw.quantile(x[::-1], 9875, x), -2)


class Historical(TestCase):
    def test_independent_pair_sums(self):
        result = nw.analyze()
        self.assertEqual(result.to_csv(index=False),
                         (nw.opening.ROOT/'2027-01-02-ncaabb-00-intervals.csv').read_text())
        frame, _ = nw.opening.inputs()
        rng = np.random.default_rng(20270101)
        draws = {}
        for year, w in frame.groupby('year'):
            ix = rng.integers([20]*10 + [21], size=(500000, 11))

            def total(x):
                return (x[:-1]+x[1:])[ix[:, :10]].sum(axis=1)+x[ix[:, 10]]

            mass = (w.n_t*w.n_a/(w.n_t+w.n_a).clip(lower=1)).to_numpy()
            den = total(mass)
            for score in nw.opening.SCORES:
                draws[year, score] = total(mass*w[score].to_numpy())/np.where(den, den, np.nan)
        for r in result.itertuples():
            x = draws[r.year, r.score].copy()
            if r.base != 'season':
                x -= draws[r.base, r.score]
                self.assertEqual((x <= 0).sum(), r.nonpositive)
                self.assertEqual(r.passes, r.adverse_high < .0125)
                self.assertEqual(r.passes, r.grid_low > 0)
                # Two one-sided 99% Wilson bounds for Monte Carlo consistency.
                lower = 1-nw.opening.upper(r.draws-r.missing-r.nonpositive, r.draws)
                self.assertLess(lower, r.adverse_low)
                self.assertGreater(r.upper99, r.adverse_high)
            self.assertEqual(np.isnan(x).sum(), r.missing)
            q = (1-r.coverage)/2
            np.testing.assert_allclose(np.nanquantile(x, [q, 1-q]), [r.low, r.high],
                                       atol=1e-12, rtol=0)
            self.assertEqual(np.sign(r.low), np.sign(r.grid_low))
            self.assertEqual(np.sign(r.high), np.sign(r.grid_high))
