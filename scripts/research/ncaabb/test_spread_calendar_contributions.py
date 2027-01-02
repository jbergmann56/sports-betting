"""Synthetic checks for the additive M8g calculation."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_contributions as m


class ContributionTests(unittest.TestCase):
    def setUp(self):
        self.z = pd.DataFrame(dict(week=[1, 1, 1, 2, 2], y=[1, 0, 1, 0, 0],
                                   reduced=[True, True, False, True, False],
                                   v4=.6, broader=[.55, .55, .65, .55, .65],
                                   start=10., move=5.,
                                   part=["narrow", "additional", "outside", "narrow", "outside"]))
        self.grid = pd.Index([1, 2, 3])

    def test_partition(self):
        a = pd.Series([True, False, False])
        b = pd.Series([True, True, False])
        self.assertEqual(m.partition(a, b).tolist(), list(m.PARTS))
        for wide in [~b, b[::-1], b.astype(int)]:
            with self.assertRaises(ValueError):
                m.partition(a, wide)

    def test_signed_contributions_and_repeated_weeks(self):
        w = m.weekly(m.aggregate(self.z, "brier"), self.grid)
        np.testing.assert_allclose(w.mass, [2/3, .5, 0])
        r = m.ratios(w, np.array([[1, 0, 1], [2, 1, 0]]))
        self.assertAlmostEqual(r["narrow"][0], .0425/2)
        self.assertAlmostEqual(r["additional"][0], -.0575/2)
        self.assertAlmostEqual(r["outside"][0], .0375)
        self.assertAlmostEqual(sum(r.values())[1], (4/3*.03-.5*.12)/(4/3+.5))

    def test_log_direction(self):
        w = m.weekly(m.aggregate(self.z, "log"), self.grid)
        r = m.ratios(w, np.array([[0, 1, 0]]))
        self.assertAlmostEqual(sum(r.values())[0], np.log(.35/.45))

    def test_empty_draw(self):
        w = m.weekly(m.aggregate(self.z, "log"), self.grid)
        with self.assertRaises(ValueError):
            m.ratios(w, np.array([[0, 0, 3]]))

    def test_bad_inputs(self):
        for bad in [self.z.iloc[:-1], self.z.assign(v4=1), self.z.assign(y=-1),
                    self.z.assign(part="unassigned")]:
            with self.assertRaises(ValueError):
                m.aggregate(bad, "brier")

    def test_incomplete_calendar(self):
        with self.assertRaises(ValueError):
            m.weekly(m.aggregate(self.z, "brier"), self.grid[1:])
