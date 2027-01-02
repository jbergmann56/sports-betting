"""Independent checks of distinct weeks, orientation and retained support."""
from collections import Counter
from itertools import product
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_close as close


class CloseTests(unittest.TestCase):
    def test_histogram_against_brute_force(self):
        for length, n, count, singleton in [(2, 5, 2, True), (2, 4, 2, True), (3, 5, 2, False)]:
            active = np.array([False, True, True, True, False])
            grid = (np.arange(n)[:, None]+np.arange(length)) % 5
            options = [list(map(set, grid))]*count
            if singleton:
                options.append([{i} for i in range(5)])
            expected = Counter(len(set.union(*draw) & {1, 2, 3}) for draw in product(*options))
            self.assertEqual(close.support(active, grid, count, singleton), expected)

    def test_complement_invariance(self):
        g = pd.DataFrame({'v4': [.7, .6], 'broader': [.6, .55], 'y': [1, 0]})
        original = close.terms(g)
        self.assertAlmostEqual(original[2], 0)
        self.assertAlmostEqual(original[3], .025)
        g.loc[0] = 1-g.loc[0]
        close.check(close.terms(g), original)

    def test_unsupported_week(self):
        z = pd.DataFrame({'v4': [.7]*4, 'broader': [.6, .8, .8, .6],
                          'y': [1, 0, 1, 1], 'reduced': [True, False, False, True],
                          'week': [0, 0, 0, 1]})
        m, v = close.weekly(z, pd.Index([0, 1, 2]))
        close.check(m, [2/3, 0, 0])
        self.assertAlmostEqual(v[0, 6], .07-(.15-.05)/2)
        with self.assertRaises(ValueError):
            close.weekly(z[z.reduced], pd.Index([0, 1, 2]))

    def test_expected_number_of_distinct_weeks(self):
        for r in close.read('06-support').itertuples():
            width, n, _ = close.DESIGNS[r.design]
            blocks, single = divmod(21, width)
            # Active weeks are internal, so each occurs in exactly width starts.
            seen = 1-(1-width/n)**blocks*(20/21)**single
            self.assertAlmostEqual(r.expected, seen*r.active)
            self.assertTrue(r.p_empty < r.p_at_most_two < 1)
