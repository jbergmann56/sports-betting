"""M10a. Synthetic edge cases and an independent block-sum calculation."""
from unittest import TestCase

import numpy as np

from scripts.research.ncaabb import spread_calendar_pairs as pairs


class Synthetic(TestCase):
    def test_boundary_and_singleton(self):
        starts = np.array([[20]*10 + [4]])
        self.assertEqual(pairs.expand(starts).tolist(), [[20, 0]*10 + [4]])

    def test_empty_and_repeated(self):
        index = np.array([[0, 0, 0], [1, 2, 1]])
        x = pairs.resample(np.array([0, 2, 1]), np.array([[0, 0], [1, -1], [6, 9]]), index)
        self.assertTrue(np.isnan(x[0]).all())
        np.testing.assert_allclose(x[1], [2, 1])

    def test_unsupported_is_adverse(self):
        d = np.ones((1000, 2))
        d[:20] = np.nan
        d[20] = 0
        r = pairs.summarize(d, [1, 1], 2025, 2024)[0]
        self.assertAlmostEqual(r['conditional'], 1/980)
        self.assertEqual(r['adverse'], .021)
        self.assertFalse(r['passes'])
        self.assertGreater(r['upper99'], .021)

    def test_no_support(self):
        with self.assertRaises(ValueError):
            pairs.summarize(np.full((5, 2), np.nan), [1, 1], 2025)


class Reproduction(TestCase):
    def test_full_draws(self):
        weekly, _ = pairs.inputs()
        actual = pairs.analyze()
        self.assertEqual(len(actual), 10)
        rng = np.random.default_rng(20270101)
        draws = {}
        for year, w in weekly.groupby('year'):
            m = (w.n_t*w.n_a/(w.n_t+w.n_a).clip(lower=1)).to_numpy()
            np.testing.assert_allclose(m, w.mass, atol=1e-12, rtol=0)
            start = rng.integers(21, size=(500000, 11))

            def aggregate(x):
                pair = x + np.roll(x, -1)
                return pair[start[:, :10]].sum(axis=1) + x[start[:, 10]]

            den = aggregate(m)
            for score in pairs.SCORES:
                num = aggregate(m*w[score].to_numpy())
                draws[year, score] = num/np.where(den > 0, den, np.nan)
        for row in actual.itertuples():
            x = draws[row.year, row.score].copy()
            if row.base != 'season':
                x -= draws[row.base, row.score]
                self.assertEqual((x <= 0).sum(), row.nonpositive)
            self.assertEqual(np.isnan(x).sum(), row.missing)
            q = .025 if row.base == 'season' else .0125
            np.testing.assert_allclose(np.nanquantile(x, [q, 1-q]), [row.low, row.high],
                                       rtol=0, atol=1e-12)
