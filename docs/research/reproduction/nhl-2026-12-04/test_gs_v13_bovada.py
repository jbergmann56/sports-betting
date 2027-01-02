import unittest
from fractions import Fraction

import numpy as np

from gs_v13_bovada import MODELS, compare, probability, select_primary, summarize
from gs_v13_bovada_check import evaluate, exact


class V13Inputs(unittest.TestCase):
    def test_even_and_invalid_odds(self):
        self.assertEqual(probability("EVEN", "-100"), (Fraction(1, 2), 2))
        for v in ("-99", "0", "", "N/A"):
            with self.assertRaises(ValueError):
                probability(v, "+100")

    def test_exact_boundaries_right_insert(self):
        for i, pair in enumerate(((175, -208), (120, -125), (-125, 120), (-208, 175)), 1):
            p, k = probability(*map(str, pair))
            self.assertEqual(p, Fraction(25+10*i, 100))
            self.assertEqual(k, i)

    def test_december_27_clocks(self):
        self.assertEqual(probability("+175", "-210")[1], 0)
        self.assertEqual(probability("-133", "+112")[1], 2)
        self.assertEqual(probability("-135", "+115")[1], 3)

    def test_primary_and_secondary_separation(self):
        first = dict(capture_utc="20241009134022", primary=0)
        second = dict(capture_utc="20241009181116", primary=1)
        self.assertIs(select_primary([second, first]), second)
        for bad in ([first], [second, second], [first, dict(first, primary=1)],
                    [dict(first, primary=1), dict(second, primary=0)]):
            with self.assertRaises((AssertionError, ValueError)):
                select_primary(bad)

    def test_absolute_mass_and_common_support(self):
        p = np.array([.2, .1, .7])
        q = np.array([.3, .2, .5])
        r = compare(p, q, p, -1)
        self.assertAlmostEqual(r["tv"], .2)
        self.assertAlmostEqual(r["change_mean"], -.3)
        self.assertAlmostEqual(r["change_home"], -.2)
        self.assertAlmostEqual(r["change_tie"], .1)
        with self.assertRaises(AssertionError):
            compare(p, q[:-1], p, -1)

    def test_no_duplicate_dates_and_tie_filter(self):
        p = np.array([.25, .25, .5])
        rows = [dict(date=str(m), margin=m, primary=1, week="w", response_sha256="1",
                     **compare(p, p, p, m)) for m in (0, 1)]
        rps, brier, loss = summarize(rows)
        self.assertEqual((rps["dates"], brier["dates"], loss["dates"], loss["omitted"]), (2, 2, 1, 1))
        self.assertEqual(loss["responses"], 1)
        self.assertTrue(all(loss[key] == loss["sbr"] for key in MODELS))
        for bad in (rows+rows, [dict(rows[1], primary=0)]):
            with self.assertRaises(ValueError):
                summarize(bad)

    def test_exact_convolution_and_score(self):
        dist = exact([{-1: 1, 1: 1}, {-1: 1, 1: 1}])
        self.assertEqual(dist[0], Fraction(1, 2))
        score = evaluate(dist, 0)
        self.assertEqual(score["rps"], Fraction(1, 4))
        self.assertIsNone(score["decisive_log"])
