"""Synthetic tests for fixed-denominator joint attribution."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_joint_terms as m


def sample():
    return pd.DataFrame(dict(week=[m.WEEK]*3, reduced=[True, True, False],
                             v4=[.6, .4, .6], broader=[.55, .42, .65], y=[1, 1, 0]))


class JointTermTests(unittest.TestCase):
    def test_coefficients_and_decomposition(self):
        z = sample()
        b = m.contributions(z)["brier"]
        m.check(b.total, ((z.broader-z.y)**2-(z.v4-z.y)**2)*[1/3, 1/3, -2/3])
        m.check(b.total, b.start+b.outcome+b.squared)
        m.check(b.outcome_minus_other, 2*b.outcome-b.total)
        m.check(b.outcome, [.05/3, -.02/3, -.05*2/3])

    def test_allocations_agree_only_in_aggregate(self):
        b = m.contributions(sample())["brier"]
        self.assertNotAlmostEqual(b.means.iloc[0], b.alt_means.iloc[0])
        m.check(b.means.sum(), b.alt_means.sum())
        m.check(b.covariance.sum(), b.alt_covariance.sum())
        m.check(b.means+b.covariance, b.alt_means+b.alt_covariance)

    def test_log_identity(self):
        z = sample()
        a = m.contributions(z)["log"]
        m.check(a.total, a.linear+a.remainder)
        m.check(a.total, np.log([.6/.55, .4/.42, .4/.35])*[1/3, 1/3, -2/3])

    def test_partition_with_direction_and_precision(self):
        a, b = m.PROFILE
        z = pd.DataFrame(dict(week=[m.WEEK]*2+[m.WEEK+pd.Timedelta(days=7)]*2,
                              reduced=[False, True, False, False],
                              start=[a+1e-11, a, a, a+1e-8], move=[b]*4))
        parts = m.masks(z)
        for i, key in enumerate(("overlap", "week_only", "profile_only", "retained")):
            self.assertEqual(list(z.index[parts[key]]), [i])
        self.assertEqual(parts["union"].sum(), 3)

    def test_unpaired_week_rejected(self):
        with self.assertRaises(ValueError):
            m.contributions(sample().iloc[:2])

    def test_active_omissions(self):
        x = np.ones(10022)
        x[-1] = -1.
        r = m.stats(x, np.arange(21) >= 11)
        self.assertEqual((r["same_sign"], r["active"]), (9, 10))
        x[43] = np.nan
        with self.assertRaises(ValueError):
            m.stats(x, np.arange(21) >= 11)
