"""M7c synthetic checks. Only invented game outcomes and forecasts."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_calendar_bridge import cells, match, paths


class Bridge(unittest.TestCase):
    def setUp(self):
        self.grid = pd.date_range("2023-01-02", periods=3, freq="W-MON")
        self.g = pd.DataFrame(dict(
            week=self.grid[[0, 0, 0, 1, 1, 1, 0, 1]],
            v4=[.8, .7, .3, .8, .7, .3, .4, .6],
            broader=[.6, .8, .2, .6, .8, .2, .5, .4],
            y=[0, 0, 1, 0, 0, 1, 1, 0],
            book=["draftkings", "other", "other", "draftkings", "other", "other", "other", "other"],
            equal=[True]*4+[False, True, False, False],
            base=[True, True, False, True, True, True, True, True]))
        self.draws = np.array([[0, 0, 0], [1, 1, 1], [0, 1, 2]])

    def test_weighting_and_denominators(self):
        s = cells(self.g, self.grid, self.draws)
        # Both toward and signed away changes favor reductions. Tie and crossing contribute 0.
        self.assertAlmostEqual(s[0][0, 0], (-.28*544-.15*3579)/4123)
        self.assertAlmostEqual(s[1][0, 0], (-.28-.15)/2)
        self.assertAlmostEqual(s[7][0, 0], (-.28*2-.15*4)/8)
        self.assertAlmostEqual(s[7][0, 1], (2*np.log(.2/.4)-4*np.log(.3/.2))/8)

    def test_calendar_and_shared_draws(self):
        s = cells(self.g, self.grid, self.draws)
        for v in s.values():
            match(v[[0, 1, 2]], v[[-1, -2, -3]])
        match(s[3][2], s[7][2])
        self.assertNotEqual(s[3][1, 0], s[7][1, 0])

    def test_three_way_interaction(self):
        s = {i: np.zeros((2, 2)) for i in range(8)}
        s[7] += 3.
        v, orders = paths(s)
        self.assertEqual(orders.order.nunique(), 6)
        for key in ("weights", "prices", "calendar"):
            match(v["average_"+key], 1.)
        match(v["step_calendar"], 3.)

    def test_absent_source(self):
        with self.assertRaises(ValueError):
            cells(self.g.assign(book="other"), self.grid, self.draws)

    def test_empty_stratum_draw(self):
        g = self.g.copy()
        g.loc[0, "book"] = "other"
        with self.assertRaises(ValueError):
            cells(g, self.grid, self.draws)

    def test_bad_keys(self):
        for g in (pd.concat([self.g, self.g]), self.g.assign(equal=None)):
            with self.assertRaises(ValueError):
                cells(g, self.grid, self.draws)
