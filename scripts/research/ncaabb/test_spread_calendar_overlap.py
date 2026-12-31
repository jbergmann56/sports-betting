"""Synthetic checks for M8a."""
import unittest

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from scripts.research.ncaabb import spread_calendar_overlap as m


class Overlap(unittest.TestCase):
    def test_direction_and_exclusions(self):
        f = pd.DataFrame(dict(week=1, v4=[.6, .4, .4, .6, .5, .4, .6],
                              broader=[.55, .45, .3, .4, .6, .5, .6]))
        x = m.features(f)
        self.assertEqual(x.reduced.tolist(), [True, True, False])
        np.testing.assert_allclose(x.start, [10, 10, 10])
        np.testing.assert_allclose(x.move, [5, 5, 10])

    def test_joint_boundary(self):
        row = m.compare(np.array([[2., 1.]]), np.array([[2.5, 1.5], [2., 1.51], [2.51, 1.]]), .5)
        self.assertEqual(row["peer_a"], 1)

    def test_reuse(self):
        row = m.compare(np.ones((5, 2)), np.ones((1, 2)), 0)
        self.assertEqual((row["peer_t"], row["peer_a"], row["pairs"]), (5, 1, 1))

    def test_augmenting_path(self):
        t = np.array([[1., .2], [.6, .2]])
        a = np.array([[1., .2], [1.4, .2]])
        self.assertEqual(m.compare(t, a, .5)["pairs"], 2)

    def test_assignment_and_symmetry(self):
        rng = np.random.default_rng(12)
        for n in (1, 4, 15):
            t, a = rng.random((n, 2)), rng.random((7, 2))
            for b in m.WIDTHS:
                e = np.max(abs(t[:, None]-a), axis=2) <= b
                idx = linear_sum_assignment(e.astype(int), maximize=True)
                self.assertEqual(m.compare(t, a, b)["pairs"], e[idx].sum())
                self.assertEqual(m.compare(a, t, b)["pairs"], e[idx].sum())

    def test_gap_cancellation(self):
        t, a = np.ones((2, 2)), np.ones((3, 2))*2
        s = m.summarize(pd.DataFrame([m.compare(t, a, .5), m.compare(a, t, .5)]))
        self.assertEqual(s["matched_weeks"], 0)
        self.assertEqual(s["start_gap"], 0.)
        self.assertEqual(s["start_abs_gap"], 1.)

    def test_invalid(self):
        for z in [np.empty((0, 2)), np.array([[1, np.nan]]), np.ones((3, 1))]:
            with self.assertRaises((AssertionError, ValueError)):
                m.compare(z, np.ones((1, 2)), .5)
