import unittest

from window_variance import aggregate, daily, omit_week


def game(i, date, w, y):
    return dict(gid=i, day=date, analysis_week=w, monday="m"+date, fallback=i == 1, y=y,
                Market=.5, Day0_short=.75 if y else .25, Day0_expanded=.25 if y else .75)


class WindowTests(unittest.TestCase):
    def setUp(self):
        self.games = [game(1, "a", 1, 1), game(2, "a", 1, 0), game(3, "b", 1, 1), game(4, "c", 2, 0)]
        self.days = daily(self.games, 2024)

    def test_weight_games(self):
        m, s, e = aggregate(self.days)
        self.assertEqual((m["brier"], s["brier"], e["brier"]), (.25, .0625, .5625))
        self.assertEqual(s["brier_vs_market"], -.1875)

    def test_center_per_date(self):
        m, s, e = aggregate(self.days)
        self.assertEqual(m["outcome_var"], .125)
        self.assertEqual(s["minus_twice_cov"], -.125)
        self.assertEqual(e["minus_twice_cov"], .125)

    def test_omit_by_week(self):
        a = omit_week(self.games, self.days, 2024, "analysis_week", 1)[0]
        b = omit_week(self.games, self.days, 2024, "monday", "ma")[0]
        self.assertEqual((a["games"], b["games"], a["opening_fallbacks"]), (1, 2, 0))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            daily(self.games+self.games, 2024)

    def test_split_date(self):
        games = self.games+[game(5, "a", 2, 0)]
        days = daily(games, 2024)
        self.assertEqual(days[0]["analysis_week"], "1|2")
        row = omit_week(games, days, 2024, "analysis_week", 1)[0]
        self.assertEqual((row["games"], row["dates"], row["outcome_var"]), (2, 2, 0))
        row = omit_week(games, days, 2024, "analysis_week", 2)[0]
        self.assertEqual((row["games"], row["dates"], row["outcome_var"]), (3, 2, 1/6))

    def test_week_missing(self):
        with self.assertRaises(ValueError):
            omit_week(self.games, self.days, 2024, "analysis_week", 3)
