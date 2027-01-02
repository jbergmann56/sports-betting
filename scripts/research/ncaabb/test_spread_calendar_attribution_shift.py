"""Synthetic M9f checks for paired contrasts and component integrity."""
import unittest

import numpy as np

from scripts.research.ncaabb import spread_calendar_attribution_shift as m


def sample():
    x = np.linspace(-1, 1, 10022)
    terms = dict(start=x, means=.5*x+.3, covariance=.5*x-.1, outcome=x+.2,
                 linear=2*x+.2, squared=-x, total=x+.2)
    return {("contrast", k): v for k, v in terms.items()}


class AttributionTests(unittest.TestCase):
    def test_common_variation_cancels(self):
        a = m.attribution(sample())
        m.check(a["outcome_minus_start"], np.full(10022, .2))
        m.check(a["means_minus_covariance"], np.full(10022, .4))

    def test_reversed_draws_fail(self):
        a = sample()
        a["contrast", "means"][1:10001] = a["contrast", "means"][10000:0:-1].copy()
        with self.assertRaises(AssertionError):
            m.attribution(a)

    def test_omission_drift(self):
        for key in ("start", "covariance", "squared"):
            a = sample()
            a["contrast", key][-1] += 1e-9
            with self.subTest(key=key), self.assertRaises(AssertionError):
                m.attribution(a)

    def test_no_broadcasting(self):
        a = sample()
        a["contrast", "means"] = np.ones(1)
        with self.assertRaises(ValueError):
            m.attribution(a)

    def test_missing_support(self):
        a = sample()
        a["contrast", "outcome"][234] = np.nan
        with self.assertRaises(AssertionError):
            m.attribution(a)

    def test_stable_omissions_do_not_imply_support(self):
        a = sample()
        a["contrast", "start"][1:301] += 1
        a["contrast", "linear"][1:301] += 1
        a["contrast", "total"][1:301] += 1
        x = m.attribution(a)["outcome_minus_start"]
        result, _ = m.shift.contrast(x, np.zeros_like(x))
        self.assertEqual(result["same_sign"], 42)
        self.assertEqual(result["nonpositive"], 300)
        self.assertFalse(result["supported"])
