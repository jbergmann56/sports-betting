"""M6c checks with synthetic games and the pinned opening totals."""
from pathlib import Path
import unittest

import numpy as np

from scripts.research.ncaabb import spread_equal_week_split as ws


def week(p, y):
    x = np.asarray(p)-.5
    z = np.asarray(y)-.5
    return [len(p), x.sum(), z.sum(), x@x, x@z, (x-z)@(x-z)]


class WeekTests(unittest.TestCase):
    def test_only_within(self):
        a = np.array([week([0, 1], [0, 1]), week([.25, .75], [0, 1])])
        ws.match(ws.metrics(ws.split(a, np.ones((1, 2))))[0, :3], [-.375, 0., -.375])

    def test_only_between(self):
        a = np.array([week([0], [0]), week([1], [1])])
        result = ws.metrics(ws.split(a, np.ones((1, 2))))[0]
        ws.match(result[:3], [0., -.5, -.5])
        self.assertTrue(np.isnan(result[5]))

    def test_recenter_repeated_unequal_weeks(self):
        a = np.array([week([0], [1]), week([.25, .5, .75], [0, 1, 0]), week([], [])])
        p = [0, 0, .25, .5, .75]
        y = [1, 1, 0, 1, 0]
        v = ws.metrics(ws.split(a, np.array([[2, 1, 3]])))[0]
        ws.match(v[2], -2*np.cov(p, y, ddof=0)[0, 1])
        ws.match(v[0], 0)
        ws.match(v[8], np.var(p))

    def test_empty_draw_and_tampering(self):
        with self.assertRaises(ValueError):
            ws.split(np.array([week([], [])]), np.ones((1, 1)))
        with self.assertRaises(ValueError):
            ws.analyze(read=lambda path: b"changed")

    def test_pinned_totals(self):
        e, o = ws.analyze(Path(__file__).resolve().parents[3])
        self.assertEqual((len(e), len(o)), (33, 42))
        self.assertEqual((o.equal_games > 0).sum(), 24)
        ws.match(o.fixed_within_cost+o.fixed_between_cost, o.fixed_covariance_cost)
