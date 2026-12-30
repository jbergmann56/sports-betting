"""M7b synthetic checks for centered metrics, pairing and support."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_calendar_tracking import compare


class CalendarTracking(unittest.TestCase):
    def setUp(self):
        self.grid = pd.date_range("2024-01-01", periods=3, freq="W-MON")
        self.h = pd.DataFrame(dict(week=self.grid[[0, 0, 1, 1, 1]],
                                   v4=[.3, .7, .2, .5, .8], y=[0, 1, 0, 1, 0]))
        self.h["broader"] = .5 + .5*(self.h.v4-.5)
        self.draws = np.array([[0, 0, 0], [1, 1, 1], [0, 0, 1]])

    def test_scaling_preserves_correlation(self):
        t, _ = compare(self.h, self.grid, self.draws)
        np.testing.assert_allclose(t.delta_r, 0, atol=1e-12)
        np.testing.assert_allclose(t.broader_sd, .5*t.v4_sd)
        np.testing.assert_allclose(t.within, t.dispersion, atol=1e-12)

    def test_weekly_shifts_preserve_tracking(self):
        g = self.h.copy()
        g["broader"] = g.v4+np.where(g.week == self.grid[0], .1, -.1)
        t, _ = compare(g, self.grid, self.draws)
        np.testing.assert_allclose(t[["delta_r", "delta_sd", "within"]], 0, atol=1e-12)
        np.testing.assert_allclose(t.brier, t.weekly_means, atol=1e-12)
        self.assertGreater(abs(t.between_alignment.iloc[0]), 0)

    def test_sign_reversal(self):
        g = self.h.assign(broader=1-self.h.v4)
        t, _ = compare(g, self.grid, self.draws)
        np.testing.assert_allclose(t.v4_r, -t.broader_r, atol=1e-12)
        np.testing.assert_allclose(t.within, t.correlation, atol=1e-12)
        np.testing.assert_allclose(t.squared_distance, 0, atol=1e-12)

    def test_whole_weeks_and_game_weights(self):
        t, _ = compare(self.h, self.grid, self.draws)
        np.testing.assert_allclose(t.iloc[[0, 1, 2]], t.iloc[[-1, -2, -3]], atol=1e-12)
        a = self.h.iloc[[0, 1, 0, 1, 2, 3, 4]]
        self.assertAlmostEqual(t.brier.iloc[3], ((a.broader-a.y)**2-(a.v4-a.y)**2).mean())

    def test_unsupported(self):
        for g in (self.h.assign(broader=.5), self.h.assign(y=1), pd.concat([self.h]*2)):
            with self.assertRaises(ValueError):
                compare(g, self.grid, self.draws)

    def test_empty_and_invalid_draws(self):
        for ix in ([2, 2, 2], [0, -1, 2], [0, 1, 3]):
            with self.assertRaises(ValueError):
                compare(self.h, self.grid, np.array([ix]))
