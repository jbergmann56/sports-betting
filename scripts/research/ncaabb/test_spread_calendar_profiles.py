"""Synthetic calendar and distinct-profile checks for M8f."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_profiles as m


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.z = pd.DataFrame(dict(week=[1, 1, 2, 2], reduced=[True, False]*2,
                                   start=[1., 3., 3., 1.], move=[.1]*4))

    def test_only_between(self):
        x, p, pairs = m.coverage(self.z)
        self.assertEqual(x.both.tolist(), [0, 2]*3)
        self.assertTrue(x.new_between.eq(4).all())
        self.assertEqual((len(p), len(pairs)), (4, 4))

    def test_no_double_count(self):
        x, p, pairs = m.coverage(self.z.assign(start=1.))
        self.assertTrue(x.unique_total.eq(4).all())
        self.assertTrue(x.new_between.eq(0).all())
        self.assertEqual((len(p), len(pairs)), (2, 1))

    def test_multiplicity(self):
        z = pd.concat([self.z, self.z.iloc[[0]]], ignore_index=True)
        x, _, _ = m.coverage(z)
        self.assertEqual(x.both.tolist(), [0, 3]*3)
        self.assertTrue(x.unique_total.eq(5).all())

    def test_inclusive(self):
        x, _, _ = m.coverage(self.z.assign(start=[1., 2., 1., 2.]))
        self.assertEqual(x.both.tolist(), [0, 0, 0, 0, 2, 2])

    def test_row_order_and_outcome_irrelevant(self):
        a = m.coverage(self.z.assign(y=1))
        b = m.coverage(self.z.iloc[::-1].assign(y=0))
        for first, second in zip(a, b):
            pd.testing.assert_frame_equal(first, second)

    def test_invalid(self):
        for invalid in (self.z.assign(start=np.nan), self.z.assign(week=1),
                        self.z.assign(reduced=True), pd.concat([self.z]*2)):
            with self.assertRaises((ValueError, AssertionError)):
                m.coverage(invalid)
