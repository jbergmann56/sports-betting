import unittest
from market_adjustment import measure


class Adjustment(unittest.TestCase):
    def setUp(self):
        self.games = [dict(gid=i, day=i, monday=w, fallback=f, Day0_short=p, Market=.5, y=y)
                      for i, (w, f, p, y) in enumerate([
                          ("a", True, .7, 1), ("a", False, .7, 0), ("b", False, .5, 0)])]

    def test_positive_alignment(self):
        row = measure(self.games[:1], "Day0_short", "full")
        self.assertAlmostEqual(row["mean_square"], .04)
        self.assertAlmostEqual(row["twice_alignment"], .2)
        self.assertAlmostEqual(row["brier_gap"], -.16)

    def test_opposite_signs(self):
        row = measure(self.games, "Day0_short", "full")
        self.assertEqual(row["twice_alignment"], 0.)
        self.assertAlmostEqual(row["brier_gap"], .08/3)
        other = measure(self.games, "Day0_short", "retained")
        self.assertEqual(other["games"], 2)
        self.assertAlmostEqual(other["twice_alignment"], -.1)
        self.assertAlmostEqual(other["brier_gap"], .12)

    def test_omit_week_and_equal_forecast(self):
        r = measure(self.games, "Day0_short", "full", "a")
        self.assertEqual((r["games"], r["fallbacks"], r["rms_adjustment"], r["brier_gap"]), (1, 0, 0, 0))

    def test_invalid(self):
        for rows, sample, week in (([], "full", ""), (self.games*2, "full", ""),
                                   (self.games, "full", "c"), (self.games, "other", ""),
                                   ([dict(self.games[1], Market=float("nan"))], "full", "")):
            with self.assertRaises(ValueError):
                measure(rows, "Day0_short", sample, week)
