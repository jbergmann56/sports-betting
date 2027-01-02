"""Synthetic checks for shared-bin weights, boundaries and empty support."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_cells as m


class FixedCells(unittest.TestCase):
    def setUp(self):
        self.x = pd.DataFrame(dict(week=[1, 1, 1, 2, 2, 3], reduced=[True, True, False,
                                  True, False, False], start=[.5, .6, .7, .5, .7, .6],
                                  move=[.1, .1, .2, .2, .1, .2]))

    def test_boundaries(self):
        x = self.x.assign(start=[.49999, .5, .50001, .99, 1., 1.1])
        self.assertEqual(m.assign(x).start_bin.tolist(), [0, 1, 1, 1, 2, 2])

    def test_no_cross_week_or_cross_bin(self):
        x = self.x.assign(move=[.1, .1, .5, .5, .1, .1])
        c = m.summarize(m.tabulate(m.assign(x)))
        self.assertEqual((c["shared"], c["pairs"], c["kept_weeks"]), (0, 0, 0))
        self.assertNotIn("ess_t", c)

    def test_one_group(self):
        z = m.assign(self.x[self.x.reduced])
        self.assertEqual(m.summarize(m.tabulate(z))["kept_nt"], 0)

    def test_mass(self):
        z = m.assign(self.x)
        np.testing.assert_allclose(z.weight, [1/3, 1/3, 2/3, .5, .5, 0])
        c = m.summarize(m.tabulate(z))
        self.assertEqual((c["pairs"], c["kept_nt"], c["kept_na"]), (2, 3, 2))
        self.assertAlmostEqual(c["max_week"], 4/7)

    def test_game_weight_identity(self):
        z = m.assign(self.x)
        c = m.summarize(m.tabulate(z))
        for flag, label in [(True, "t"), (False, "a")]:
            h = z[z.reduced == flag]
            w = h.weight/h.weight.sum()
            self.assertAlmostEqual(c["ess_"+label], 1/(w@w))
            self.assertAlmostEqual(c["peak_"+label], w.max())
            for k in ("start", "move"):
                self.assertAlmostEqual(c[k+"_"+label], w@h[k])

    def test_shift_and_shuffle(self):
        def frame(x):
            return m.tabulate(m.assign(x, .5, .25))
        pd.testing.assert_frame_equal(frame(self.x), frame(self.x.iloc[::-1]))

    def test_invalid(self):
        for x in [self.x.assign(start=np.nan), self.x.assign(move=-1),
                  pd.concat([self.x, self.x])]:
            with self.assertRaises((ValueError, AssertionError)):
                m.assign(x)

    def test_repeated_values(self):
        x = self.x.copy()
        x.loc[3, "move"] = x.loc[0, "move"]
        v = m.profiles(m.assign(x))
        self.assertEqual(v.games.sum(), 5)
        self.assertEqual(v.weeks.max(), 2)
        self.assertEqual(len(v), 4)
