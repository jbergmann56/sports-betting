import unittest
from math import log

from ml_rate_coverage import archived_rate, compute, daily, reconcile, summarize
from test_ml_rank_coverage import fixture


class RateCoverage(unittest.TestCase):
    def test_archived_precision(self):
        self.assertEqual(archived_rate("0.5371428571", 752, 1400), .5371428571)
        with self.assertRaises(AssertionError):
            archived_rate("0.5371428572", 752, 1400)

    def test_single_outcome(self):
        r = summarize(daily(fixture()[:1], .6), "date")
        self.assertEqual(r["observed"], 1)
        self.assertAlmostEqual(r["anchor_bias"], -.2)
        self.assertAlmostEqual(r["brier_gap"], -.12)
        self.assertAlmostEqual(r["log_loss_gap"], log(.6/.8))

    def test_weights(self):
        days = daily(fixture()[:4], .6)
        a, b = (summarize(days, k) for k in ("game", "date"))
        self.assertEqual(a["observed"], .5)
        self.assertAlmostEqual(b["observed"], 2/3)
        self.assertAlmostEqual(a["anchor_predicted"], .6)
        self.assertAlmostEqual(b["anchor_predicted"], .5)
        self.assertAlmostEqual(a["rate_predicted"], b["rate_predicted"])

    def test_omit_week(self):
        games = fixture()
        for i, g in enumerate(games):
            g["verified"] = i in (0, 3, 5)
            g["week"] = g["date"]
        games.extend([dict(games[-1], game=j, date=d, week=d, verified=False)
                      for j,d in ((8,"D"),(9,"E"))])
        base, cuts, _ = compute(games, .6)
        self.assertEqual((len(base), len(cuts)), (8, 40))
        self.assertEqual(cuts[0]["games"], 6)
        self.assertEqual(base[-1]["games"], 3)
        self.assertEqual(base[-1]["dates"], 3)
        self.assertEqual(cuts[-1]["games"], 3)

    def test_parity_failure(self):
        r = summarize(daily(fixture(), .6), "game")
        ref = {k.removeprefix("anchor_"):v for k,v in r.items()}
        reconcile(r, "anchor", ref)
        with self.assertRaises(AssertionError):
            reconcile(r, "anchor", dict(ref, brier=0))

    def test_identical(self):
        r = summarize(daily([dict(g, p=.6) for g in fixture()], .6), "date")
        self.assertEqual((r["log_loss_gap"], r["brier_gap"]), (0, 0))

    def test_invalid(self):
        games = fixture()
        for bad in (games*2, [dict(games[0], won=2)], [dict(games[0], p=0)]):
            with self.assertRaises(AssertionError):
                daily(bad, .6)
        with self.assertRaises(AssertionError):
            daily(games, 1)
        with self.assertRaises(AssertionError):
            summarize([], "game")
