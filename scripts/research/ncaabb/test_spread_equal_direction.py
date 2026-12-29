"""Synthetic M6j tests. No archived observations."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_direction as d


class DirectionTests(unittest.TestCase):
    def setUp(self):
        self.g = pd.DataFrame(dict(week=[1, 1, 2, 2, 2], y=[1, 0, 0, 1, 1],
                                   v4=[.6, .3, .5, .4, .5], broader=[.45, .4, .6, .5, .5],
                                   changed=[True, True, True, True, False]))
        self.grid = pd.Index([1, 2, 3])
        self.mult = np.array([[1, 1, 1], [2, 1, 0], [0, 1, 2]])

    def test_ties(self):
        self.assertEqual(d.classify(self.g).tolist(), ["cross", "same", "tie", "tie", "unchanged"])
        self.g.loc[0, "broader"] = np.nextafter(.5, 0.)
        self.assertEqual(d.classify(self.g)[0], "cross")

    def test_group_denominator(self):
        cross, same, tie, unchanged = d.parts(self.g, self.grid, self.mult)
        self.assertAlmostEqual(cross[1, 4], 2*(.55**2-.4**2)/7)
        self.assertAlmostEqual(cross[1, 1], .15*2/7)
        self.assertAlmostEqual(same[1, 1], .1*2/7)
        self.assertAlmostEqual(tie[0, 1], -2*.1*(1-4/3)/5)
        np.testing.assert_array_equal(cross[2], 0.)
        np.testing.assert_array_equal(unchanged, 0.)

    def test_reverse(self):
        swapped = self.g.rename(columns={"v4": "broader", "broader": "v4"})
        np.testing.assert_allclose(d.parts(swapped, self.grid, self.mult),
                                   -d.parts(self.g, self.grid, self.mult), rtol=0, atol=1e-12)

    def test_raw_counts(self):
        r = list(d.support(self.g, 2023, "test"))
        self.assertEqual(sum(x["games"] for x in r), 5)
        self.assertEqual([r[0]["v4_correct"], r[0]["broader_correct"]], [1, 0])
        self.assertEqual([r[2]["v4_ties"], r[2]["broader_ties"]], [1, 1])

    def test_invalid(self):
        for key, value in (("v4", np.nan), ("broader", 0.), ("v4", 1.), ("y", .5)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                d.classify(self.g.assign(**{key: value}))
        with self.assertRaises(ValueError):
            d.classify(pd.concat([self.g, self.g]))

    def test_missing_support(self):
        self.mult[1] = [0, 0, 3]
        with self.assertRaises(ValueError):
            d.parts(self.g, self.grid, self.mult)
