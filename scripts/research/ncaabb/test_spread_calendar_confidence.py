"""M7a synthetic tests. No archived inputs or prices required."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_calendar_confidence import groups, values


class CalendarConfidence(unittest.TestCase):
    def setUp(self):
        self.grid = pd.date_range("2023-01-02", periods=3, freq="W-MON")
        self.g = pd.DataFrame(dict(
            week=self.grid[[0, 0, 0, 0, 1, 1, 1, 1, 1]],
            v4=[.8, .2, .6, .4, .7, .5, .2, .5, .7],
            broader=[.6, .4, .7, .3, .4, .6, .5, .5, .7],
            y=[0, 1, 1, 0, 0, 0, 1, 1, 1]))
        self.draws = np.array([[0, 0, 0], [1, 1, 1], [0, 1, 2]])

    def test_orientation_and_ties(self):
        self.assertEqual(groups(self.g).tolist(),
                         ["toward"]*2+["away"]*2+["cross"]+["tie"]*2+["unchanged"]*2)

    def test_population_denominator(self):
        tab, _ = values(self.g, self.grid, self.draws)
        self.assertAlmostEqual(tab.brier_toward[0], 2*(.6**2-.8**2)/9)
        self.assertAlmostEqual(tab.brier_contrast[0], 2*(.6**2-.8**2-.3**2+.4**2)/9)
        self.assertAlmostEqual(tab.log_toward[0], -2*np.log(2)/9)

    def test_pairing_and_empty_week(self):
        tab, _ = values(self.g, self.grid, self.draws)
        np.testing.assert_allclose(tab.iloc[[0, 1, 2]], tab.iloc[[-1, -2, -3]], atol=1e-14)
        self.assertEqual(tab.brier_contrast[2], 0.)
        self.assertAlmostEqual(tab.log_broader_minus_half[0], tab.log_broader[0]-np.log(2))

    def test_empty_draw(self):
        with self.assertRaises((ValueError, AssertionError)):
            values(self.g, self.grid, np.array([[2, 2, 2]]))

    def test_invalid_weeks(self):
        with self.assertRaises((ValueError, AssertionError)):
            values(self.g, self.grid[1:], self.draws)

    def test_bad_input(self):
        for sample in (pd.concat([self.g, self.g]), self.g.assign(y=2), self.g.assign(v4=1)):
            with self.assertRaises(ValueError):
                groups(sample)
