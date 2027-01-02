"""Synthetic checks and separate reconstruction from cover and movement sums."""
from unittest import TestCase

import numpy as np

from scripts.research.ncaabb import spread_calendar_pair_attribution as attr


class Synthetic(TestCase):
    def test_differences_and_empty_support(self):
        x = np.array([[-1, 2, 3, -1, 1, 4, 5], [np.nan]*7])
        y = attr.paired(x)
        np.testing.assert_array_equal(y[0, -2:], [3, 4])
        self.assertTrue(np.isnan(y[1]).all())

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            attr.paired(np.array([[np.nan]+[0.]*6]))

    def test_broken_identities(self):
        for j in range(7):
            with self.subTest(j=j), self.assertRaises(AssertionError):
                attr.paired(np.eye(7)[j:j+1])

    def test_pin(self):
        with self.assertRaises(ValueError):
            attr.prior.read('2027-01-01-ncaabb-01-weeks', 'wrong')


class Historical(TestCase):
    def test_independent_reconstruction(self):
        result = attr.comparison()
        path = attr.pairs.ROOT/'2027-01-02-ncaabb-03-attribution.csv'
        self.assertEqual(result.to_csv(index=False), path.read_text())
        weekly = attr.prior.read('2027-01-01-ncaabb-01-weeks', attr.WEEKS)
        for prefix, size in [('', 11), ('iid_', 21)]:
            rng = np.random.default_rng(20270101)
            values = {}
            for year, w in weekly.groupby('year'):
                ix = rng.integers(21, size=(500000, size))

                def aggregate(x):
                    if size == 21:
                        return x[ix].sum(axis=1)
                    return (x+np.roll(x, -1))[ix[:, :10]].sum(axis=1)+x[ix[:, 10]]

                m = w.mass.to_numpy()
                den = aggregate(m)
                outcome = np.zeros(21)
                means = np.zeros(21)
                for side in ('t', 'a'):
                    n = w['n_'+side].clip(lower=1).to_numpy()
                    movement = w['movement_'+side].to_numpy()
                    outcome += (2*w['covered_movement_'+side].to_numpy()-movement)/n
                    means += movement/n*(2*w['covers_'+side].to_numpy()/n-1)
                linear = (w.linear_t-w.linear_a).to_numpy()
                total = (w.total_t-w.total_a).to_numpy()
                for term, x in zip(attr.TERMS+attr.DIRECT,
                                   (linear-outcome, outcome, means, outcome-means, linear,
                                    total-linear, total, 2*outcome-linear, 2*means-outcome)):
                    values[year, term] = aggregate(m*x)/np.where(den, den, np.nan)
            for row in result.itertuples():
                x = values[row.year, row.term].copy()
                if row.base != 'season':
                    x -= values[row.base, row.term]
                    self.assertEqual((x <= 0).sum(), getattr(row, prefix+'nonpositive'))
                self.assertEqual(np.isnan(x).sum(), getattr(row, prefix+'missing'))
                q = (1-row.coverage)/2
                expected = [getattr(row, prefix+k) for k in ('low', 'high')]
                np.testing.assert_allclose(np.nanquantile(x, [q, 1-q]), expected,
                                           atol=1e-12, rtol=0)
