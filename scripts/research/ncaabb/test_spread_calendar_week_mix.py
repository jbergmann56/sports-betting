"""M7f synthetic tests of composition, support, and influence."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_calendar_week_mix import compare, coverage, stats


class WeekMix(unittest.TestCase):
    def setUp(self):
        self.w = pd.DataFrame(dict(n=[4, 8, 1], nt=[3, 2, 1], na=[1, 6, 0],
                                   brier_t=[0., 2., -1.], brier_a=[0., 6., 0.],
                                   week=[1, 2, 3]))
        self.f = np.array([[1, 1, 1], [2, 1, 0], [0, 0, 1]])

    def test_composition_only(self):
        r = compare(self.w, self.f, "brier").iloc[0]
        self.assertAlmostEqual(r.within, 0)
        self.assertAlmostEqual(r.raw, 2/5-6/7)
        self.assertAlmostEqual(r.full+r.restriction+r["shift"], 0)

    def test_combined_weight(self):
        r = compare(self.w.assign(brier_a=0.), self.f, "brier")
        self.assertAlmostEqual(r.within[0], 8/12)
        self.assertAlmostEqual(r.within[1], .5)

    def test_no_shared_draw(self):
        r = compare(self.w, self.f, "brier")
        self.assertTrue(np.isnan(r.within[2]))
        x = np.ones(10022)
        x[1] = r.within[2]
        s = stats(x)
        self.assertEqual(s["undefined_draws"], 1)
        self.assertFalse(s["supported"])
        self.assertNotIn("low", s)

    def test_weight_audit(self):
        t, a = coverage(self.w)
        self.assertEqual(t["excluded"], 1)
        self.assertAlmostEqual(a["max_weight"], 1/3)
        self.assertAlmostEqual(a["effective_n"], 1/(1/9+6/81))

    def test_impossible_sum(self):
        with self.assertRaises((AssertionError, ValueError)):
            compare(self.w.assign(brier_a=1.), self.f, "brier")

    def test_no_overlap(self):
        with self.assertRaises((AssertionError, ValueError)):
            compare(self.w.assign(na=0, brier_a=0.), self.f, "brier")
