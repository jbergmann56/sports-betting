"""Synthetic checks for M9g single-week accounting and ranking."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_term_influence as m


class InfluenceTests(unittest.TestCase):
    def test_delete_directly(self):
        mass, value = np.array([1., 2., 7.]), np.array([.1, -.4, .3])
        for sign in (-1, 1):
            point, w, remove, adjust = m.split(mass, value, sign)
            for i in range(3):
                keep = np.arange(3) != i
                reduced = sign * np.average(value[keep], weights=mass[keep])
                self.assertAlmostEqual(point + remove[i], reduced * (1 - w[i]))
                self.assertAlmostEqual(point + remove[i] + adjust[i], reduced)

    def test_constant_weeks(self):
        _, _, remove, adjust = m.split(np.array([1., 3.]), np.ones(2), -1)
        m.check(remove, -adjust)

    def test_unsupported_inputs(self):
        for a in ([1, 0], [1, -1], [np.nan, 2], [1, 2, 3]):
            with self.subTest(a=a), self.assertRaises(ValueError):
                m.split(np.array(a), np.ones(2), 1)

    def test_stable_order_and_inactive_exclusion(self):
        f = pd.DataFrame(dict(week=[3, 2, 1, 4], weight=[.3, .3, .4, 0],
                              change=[-.25, .25, .1, 0]))
        r = m.rank_weeks(f, .2)
        self.assertEqual(list(r.week), [2, 3, 1])
        self.assertAlmostEqual(r.share.sum(), 1)
        self.assertLess(r.omitted.iloc[1], 0)

    def test_undefined_share(self):
        f = pd.DataFrame(dict(week=[1, 2], weight=[.5, .5], change=[0., 0.]))
        self.assertTrue(m.rank_weeks(f, .1).share.isna().all())

    def test_signed_difference(self):
        f = pd.DataFrame(dict(year=[2023]*2, week=[1, 2], n_t=[2, 2], n_a=[2, 2],
                              mass=[1., 1.], x_t=[1., 2.], x_a=[.2, .1],
                              y_t=[.1, .2], y_a=[.2, .4]))
        point, d = m.season(f, "x_minus_y", -1)
        m.check(point + d.change, [-2.1, -.9])
