import math
import unittest

import numpy as np

import gs_v13_margin as v


class MarginReplay(unittest.TestCase):
    def test_both_clubs_required(self):
        self.assertEqual(v.consensus({"A": (1, 2), "B": (1, 2)}), (1, 2))
        for records in ({"A": (1, 2)}, {"A": (1, 2), "B": (2, 1)}):
            with self.assertRaises(ValueError):
                v.consensus(records)

    def test_boundary_assignment(self):
        self.assertEqual([v.bucket(x) for x in (.34, .35, .45, .55, .65)], list(range(5)))

    def test_training_clip_shrink_and_chronology(self):
        rows = [dict(status="TRAIN", season_end="2024", bucket=i, margin=20 if i else -1)
                for i, n in enumerate([489, 754, 684, 494, 200]) for _ in range(n)]
        bins, pooled = v.fit(rows)
        self.assertAlmostEqual(pooled[13], 489/2621)
        self.assertAlmostEqual(bins[0, 0], 100*(1-489/2621)/589)
        self.assertAlmostEqual(bins[4, 0], (200+100*(1-489/2621))/300)
        rows[0]["season_end"] = "2025"
        with self.assertRaises(AssertionError):
            v.fit(rows)

    def test_home_sign_and_two_game_tie(self):
        single = np.zeros(25)
        single[11], single[13] = .75, .25
        self.assertEqual(v.score(v.distribution([single]), 1)["home"], .75)
        pair = v.score(v.distribution([single, single]), 0)
        self.assertEqual(pair["home"], .75**2)
        self.assertEqual(pair["tie"], .375)
        self.assertEqual(pair["away"], .25**2)
        self.assertIsNone(pair["decisive_log"])
        with self.assertRaises(AssertionError):
            v.distribution([2*single])

    def test_discrete_scores_and_tail(self):
        pmf = np.array([.2, .3, .5])
        home = v.score(pmf, 1)
        self.assertAlmostEqual(home["rps"], .04+.25)
        self.assertAlmostEqual(home["brier"], .04+.09+.25)
        self.assertAlmostEqual(home["decisive_log"], -math.log(.5/.7))
        self.assertAlmostEqual(v.score(pmf, 3)["rps"], 2.29)
        self.assertAlmostEqual(v.score(pmf, -3)["rps"], 2.89)
        self.assertTrue(math.isinf(v.score(np.array([0., 0., 1.]), -1)["decisive_log"]))

    def test_cluster_variance_and_sensitivity(self):
        rows = [dict(week=w, margin=1, v13_rps=float(w), pooled_rps=0.) for w in range(12) for _ in range(2)]
        check = v.paired("rps", rows)
        self.assertAlmostEqual(check["se"], np.std(np.arange(12), ddof=1)/math.sqrt(12))
        self.assertEqual((check["omit_week_min"], check["omit_week_max"]), (5., 6.))
        self.assertEqual(v.paired("rps", rows[2:])["status"], "FEW_WEEKS")
        self.assertEqual(v.paired("rps", [dict(r, v13_rps=1.) for r in rows])["status"], "ZERO_VARIANCE")

    def test_decisive_filter_and_impossible(self):
        rows = [dict(week=1, margin=0), dict(week=1, margin=-1, v13_decisive_log=math.inf,
                                            pooled_decisive_log=.5)]
        result = v.paired("decisive_log", rows)
        self.assertEqual((result["n"], result["omitted"]), (1, 1))
        self.assertEqual(result["status"], "NO_FINITE_COMPARISON")
        self.assertNotIn("p", result)

    def test_no_partial_evaluation(self):
        with self.assertRaises(AssertionError):
            v.evaluate([dict(status="EVALUATION", season_end="2025", game_id="one")])
