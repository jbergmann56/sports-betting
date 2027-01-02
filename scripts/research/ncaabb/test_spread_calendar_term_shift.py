"""Synthetic checks for the M9e signed comparison and M7h reconciliation."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_term_shift as m


def example(a, b, other="squared"):
    x = np.broadcast_to(a, (10022,)).copy()
    y = np.broadcast_to(b, (10022,)).copy()
    return {("contrast", "linear"): x, ("contrast", other): y,
            ("contrast", "total"): x+y}


class TermShiftTests(unittest.TestCase):
    def test_opposing_signs(self):
        a = m.paired(example(.7, .2), "squared")
        b = m.paired(example(.3, .5), "squared")
        r, omissions = m.contrast(a["linear_minus_squared"], b["linear_minus_squared"])
        self.assertAlmostEqual(r["shift"], .7)
        self.assertTrue(r["supported"])
        m.brier.check(omissions, np.full(42, .7))

    def test_per_draw_pairing(self):
        x = np.linspace(-2, 2, 10022)
        d = m.paired(example(x+.1, x, "remainder"), "remainder")
        m.brier.check(d["linear_minus_remainder"], np.full(len(x), .1))

    def test_invalid_draw_layout(self):
        a = example(.2, .1)
        a["contrast", "linear"] = np.array([.2])
        with self.assertRaises(ValueError):
            m.paired(a, "squared")

    def test_invalid_total(self):
        a = example(.2, .1)
        a["contrast", "total"][123] += .001
        with self.assertRaises(AssertionError):
            m.paired(a, "squared")

    def test_one_week_reversal(self):
        a = np.ones(10022)
        a[-1] = -1
        r, omit = m.contrast(a, np.zeros_like(a))
        self.assertFalse(r["supported"])
        self.assertEqual(r["same_sign"], 41)
        self.assertEqual(omit[20], -1)
        self.assertEqual(omit[-1], 1)

    def test_adjusted_only_failure(self):
        a = np.ones(10022)
        a[1:201] = -1
        r, _ = m.contrast(a, np.zeros_like(a))
        self.assertLess(r["low_adj"], 0)
        self.assertGreater(r["low"], 0)
        self.assertFalse(r["supported"])

    def test_detect_misaligned_omissions(self):
        a = pd.DataFrame(dict(week=[1, 2], shift=[.1, .1]))
        with self.assertRaises(AssertionError):
            m.verify_total(dict(shift=.1), a, dict(shift=.1), a.iloc[::-1])
