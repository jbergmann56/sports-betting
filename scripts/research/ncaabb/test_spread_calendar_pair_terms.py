"""Paired component identities and independent reconstruction for M10e."""
from unittest import TestCase

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_pair_terms as t


class Synthetic(TestCase):
    def test_signed_difference_does_not_imply_positive_total(self):
        x = np.array([[1, 2], [-3, -4], [-2, -2]])
        np.testing.assert_array_equal(t.decompose(x)[2:], [[4, 6], [-2, -2]])

    def test_inconsistent_losses(self):
        with self.assertRaises(AssertionError):
            t.decompose(np.ones((3, 2)))

    def test_paired_draws_and_empty_weeks(self):
        x = np.array([[1, -1, 0], [0, 0, 0], [3, -3, 0]])
        raw = t.pairs.resample(np.array([1, 0, 2]), x, np.array([[0, 2], [1, 1]]))
        out = t.decompose(raw[:, :, None])
        np.testing.assert_allclose(out[0, :, 0], [7/3, -7/3, 14/3, 0])
        self.assertTrue(np.isnan(out[1]).all())

    def test_pin(self):
        with self.assertRaises(ValueError):
            t.read('2027-01-01-ncaabb-22-pairs', 'wrong')


class Historical(TestCase):
    def test_pair_sums_and_shared_quantiles(self):
        result = t.analyze()
        self.assertEqual(result.to_csv(index=False),
                         (t.pairs.ROOT/'2027-01-02-ncaabb-02-components.csv').read_text())
        for score, hour in [('brier', 22), ('log', 23)]:
            rng = np.random.default_rng(20270101)
            weeks = pd.read_csv(t.pairs.ROOT/f'2026-12-31-ncaabb-{hour}-weeks.csv',
                                float_precision='round_trip')
            values = {}
            for y, w in weeks.groupby('year'):
                starts = rng.integers(21, size=(500000, 11))

                def aggregate(x):
                    pair = x + np.roll(x, -1)
                    return pair[starts[:, :10]].sum(axis=1)+x[starts[:, 10]]

                m = (w.n_t*w.n_a/(w.n_t+w.n_a).clip(lower=1)).to_numpy()
                den = aggregate(m)
                for key in ('linear', 'total'):
                    num = aggregate(m*(w[key+'_t']-w[key+'_a']).to_numpy())
                    values[y, key] = num/np.where(den, den, np.nan)
                values[y, 'remaining'] = values[y, 'total']-values[y, 'linear']
                values[y, 'difference'] = 2*values[y, 'linear']-values[y, 'total']
            for r in result[result.score == score].itertuples():
                x = values[r.year, r.term].copy()
                if r.base != 'season':
                    x -= values[r.base, r.term]
                    self.assertEqual((x <= 0).sum(), r.nonpositive)
                self.assertEqual(np.isnan(x).sum(), r.missing)
                q = (1-r.coverage)/2
                np.testing.assert_allclose(np.nanquantile(x, [q, 1-q]), [r.low, r.high],
                                           atol=1e-12, rtol=0)
