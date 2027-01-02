import math
import unittest

import numpy as np

import gs_v13_dependence as d


class DependenceTests(unittest.TestCase):
    def test_singleton_and_direction(self):
        r = d.decompose([-2.], [4.])
        self.assertEqual(r["cross"], 0)
        self.assertEqual(r["bias"], -2)
        self.assertEqual(r["relative_error_minus_one"], 0)

    def test_cross_term_counts_unordered_pairs_twice(self):
        r = d.decompose([1., 2., -3.], [2., 4., 1.])
        self.assertEqual(r["cross"], -2)
        self.assertEqual(r["individual"], 2)
        self.assertEqual(r["relative_error"], 0)
        self.assertEqual(d.decompose([2., 1.], [3., 5.])["cross"], .5)

    def test_invalid_inputs(self):
        for errors, variances in (([], []), ([1], []), ([2], [0]), ([0], [-1]),
                                  ([1], [math.inf]), ([math.nan], [2])):
            with self.assertRaises(ValueError):
                d.decompose(errors, variances)

    def test_home_orientation_and_complete_dates(self):
        game = dict(date="2024-10-04", status="EVALUATION", game_id="a", margin=1)
        ref = dict(date=game["date"], games=1, margin=1)
        pmf = np.zeros(25)
        pmf[11], pmf[13] = .75, .25
        r = d.moments([game], [pmf], ref)
        self.assertEqual((r["mean"], r["variance"], r["bias"]), (.5, .75, .5))
        for key, value in (("date", "2024-10-05"), ("status", "TRAIN"), ("margin", -1)):
            with self.assertRaises(AssertionError):
                d.moments([{**game, key: value}], [pmf], ref)
        with self.assertRaises(AssertionError):
            d.moments([game, game], [pmf, pmf], {**ref, "margin": 2, "games": 2})
        with self.assertRaises(AssertionError):
            d.moments([game], [pmf], {**ref, "games": 2})

    def test_dates_not_weeks_are_equally_weighted(self):
        rows = [dict(week=w, v13_bias=float(w)) for w in range(12)]
        rows.append(rows[0])
        r = d.cluster("bias", rows)
        self.assertAlmostEqual(r["mean"], 66/13)
        self.assertAlmostEqual(r["omit_week_min"], 55/12)
        self.assertAlmostEqual(r["omit_week_max"], 6)
        ss = (2*66/13)**2 + sum((x-66/13)**2 for x in range(1, 12))
        self.assertAlmostEqual(r["se"], math.sqrt(ss*12/11)/13)

    def test_inference_gates_and_three_test_adjustment(self):
        rows = [dict(week=w, v13_bias=float(w-2), v13_relative_error_minus_one=.3, v13_cross=0.)
                for w in range(12)]
        self.assertEqual(d.cluster("bias", rows[:-1])["status"], "FEW_WEEKS")
        a, b, c = d.family(rows)
        self.assertAlmostEqual(a["holm"], min(1., 3*a["p"]))
        for r in (b, c):
            self.assertEqual(r["status"], "ZERO_VARIANCE")
            self.assertNotIn("holm", r)
        rows[0]["v13_bias"] = math.nan
        self.assertNotIn("p", d.cluster("bias", rows))
