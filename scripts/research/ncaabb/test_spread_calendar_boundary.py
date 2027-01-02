"""M10c count validation independent of the stars-and-bars implementation."""
from itertools import product
from unittest import TestCase

import numpy as np

from scripts.research.ncaabb import spread_calendar_boundary as boundary


class ToyCalendars(TestCase):
    def test_brute_force(self):
        rng = np.random.default_rng(20270101)
        for m in ([0, 1, 0, 0, 0], [2, 0, 0, 0, 4], [1, 2, 3, 4, 5], [0, 2, 0, 1, 0]):
            mass = np.array(m)
            scores = rng.uniform(-.04, .04, size=(5, 2))
            hist, missing, total = boundary.distribution(mass, scores, .0001)
            direct = np.zeros_like(hist)
            empty = 0
            for i, j, s in product(range(4), range(4), range(5)):
                ix = [i, i+1, j, j+1, s]
                if not mass[ix].sum():
                    empty += 1
                    continue
                values = np.average(scores[ix], axis=0, weights=mass[ix])
                bins = np.floor(values/.0001).astype(int)+hist.shape[1]//2
                direct[[0, 1], bins] += 1
            np.testing.assert_array_equal(hist, direct)
            self.assertEqual((missing, total), (empty, 80))

    def test_endpoint_opportunities(self):
        # Select a single active week. Each endpoint belongs to one pair, interiors to two.
        for j in range(21):
            mass = np.eye(21)[j]
            _, missing, total = boundary.distribution(mass, np.zeros((21, 1)), .01)
            self.assertEqual(total, 21*20**10)
            self.assertEqual(missing, 20*(19 if j in (0, 20) else 18)**10)

    def test_bad_input(self):
        for mass in (np.zeros(5), np.ones(4), np.array([1, -1, 0]), np.array([1, np.nan, 1])):
            with self.assertRaises(ValueError):
                boundary.distribution(mass, np.zeros((len(mass), 1)))


class Historical(TestCase):
    def test_refinement_and_support(self):
        fine, coarse = boundary.analyze(), boundary.analyze(1e-7)
        path = boundary.opening.ROOT/'2027-01-01-ncaabb-23-boundary.csv'
        self.assertEqual(fine.to_csv(index=False), path.read_text())
        self.assertTrue((fine.worst_low >= coarse.worst_low).all())
        self.assertTrue((fine.worst_high <= coarse.worst_high).all())
        self.assertTrue((fine.delta_high < 0).all())
        self.assertEqual((fine.worst_low > .0125).tolist(), [False, False, True, True])
        self.assertEqual((fine.worst_high < .0125).tolist(), [True, True, False, False])
        for r in fine.itertuples():
            missing = 1-(1-r.empty_later/r.ordered_each)*(1-r.empty_earlier/r.ordered_each)
            self.assertAlmostEqual(missing, r.unsupported)
