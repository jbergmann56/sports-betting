"""Synthetic boundary and uncertainty checks for M7d."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_calendar_sensitivity import masks, summarize


class Sensitivity(unittest.TestCase):
    def setUp(self):
        self.g = pd.DataFrame(dict(position=[8, 9, 20, 21], model_week=[8, 8, 9, 91]))

    def test_overlap(self):
        m = masks(self.g)
        self.assertEqual([int(v.sum()) for v in m.values()], [4, 2, 2, 1])
        self.assertEqual(self.g[m["both"]].index.tolist(), [2])

    def test_invalid(self):
        for col, val in [("position", 0), ("model_week", 7), ("model_week", np.nan)]:
            with self.assertRaises((AssertionError, ValueError)):
                masks(self.g.assign(**{col: val}))

    def test_duplicate(self):
        with self.assertRaises((AssertionError, ValueError)):
            masks(pd.concat([self.g, self.g]))

    def test_zero_lower_bound(self):
        x = np.ones(10022)
        x[1:401] = 0
        self.assertFalse(summarize(x)["supported"])
        self.assertEqual(summarize(x)["zero_draws"], 400)

    def test_omissions(self):
        x = -np.ones(10022)
        self.assertTrue(summarize(x)["supported"])
        x[-1] = 0
        self.assertFalse(summarize(x)["supported"])

    def test_incomplete(self):
        with self.assertRaises((AssertionError, ValueError)):
            summarize(np.zeros(10021))
