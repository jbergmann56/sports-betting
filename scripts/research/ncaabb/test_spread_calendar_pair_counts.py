"""Independent checks for M10b including exhaustive small calendars."""
from itertools import product
from unittest import TestCase

import numpy as np

from scripts.research.ncaabb import spread_calendar_pair_counts as pc


def brute(mass, values):
    n = len(mass)
    out = []
    for draw in product(range(n), repeat=n//2+1):
        ix = list(draw) + [(x+1) % n for x in draw[:-1]]
        if mass[ix].sum():
            out.append(np.average(values[ix], weights=mass[ix], axis=0))
    return np.array(out)


class SmallCalendars(TestCase):
    def test_every_ordered_sample(self):
        rng = np.random.default_rng(1101)
        for m in ([0, 1, 0, 0, 0], [2, 1, 0, 0, 4], [1, 2, 1, 2, 3], [0, 1, 0, 2, 0]):
            mass = np.array(m)
            scores = rng.uniform(-.04, .04, size=(5, 2))
            hist, empty, total, _ = pc.distribution(mass, scores, .0001)
            direct = brute(mass, scores)
            self.assertEqual(total, 125)
            self.assertEqual(empty, total-len(direct))
            for row, values in zip(hist, direct.T):
                index = np.floor(values/.0001).astype(int)+len(row)//2
                np.testing.assert_array_equal(row, np.bincount(index, minlength=len(row)))

    def test_tails_with_ties_and_empty_draws(self):
        scores = np.arange(5)[:, None]*.005
        a, b = np.array([0, 1, 2, 0, 0]), np.array([0, 2, 0, 0, 1])
        x, y = [brute(m, scores).ravel() for m in (a, b)]
        ha, hb = [pc.distribution(m, scores, .0001)[0][0] for m in (a, b)]
        r = pc.bounds(ha, hb, 125**2)
        exact = (x[:, None] <= y).mean()
        self.assertLessEqual(r['conditional_low'], exact)
        self.assertGreaterEqual(r['conditional_high'], exact)
        self.assertAlmostEqual(r['unsupported'], 1-len(x)*len(y)/125**2)

    def test_large_integer_counts(self):
        big = 21**11
        x = np.array([big, 0, 0], dtype=np.int64)
        self.assertEqual(pc.bounds(x, x[::-1], big**2)['worst_low'], 1.)
        self.assertEqual(pc.bounds(x[::-1], x, big**2)['worst_high'], 0.)
        self.assertEqual(pc.bounds(x, x, big**2)['worst_high'], 1.)

    def test_invalid_support(self):
        for m in (np.zeros(5), np.ones(4), np.array([1., -1., 2.])):
            with self.assertRaises(ValueError):
                pc.distribution(m, np.zeros((len(m), 2)))


class Historical(TestCase):
    def test_export_and_grid_refinement(self):
        fine = pc.analyze()
        path = pc.opening.ROOT/'2027-01-01-ncaabb-23-counts.csv'
        self.assertEqual(fine.to_csv(index=False), path.read_text())
        coarse = pc.analyze(1e-7)
        self.assertTrue((coarse.worst_low <= fine.worst_low).all())
        self.assertTrue((coarse.worst_high >= fine.worst_high).all())
        self.assertEqual((fine.worst_high < .0125).tolist(), [True, True, False, False])
        self.assertEqual((fine.worst_low > .0125).tolist(), [False, False, True, True])
