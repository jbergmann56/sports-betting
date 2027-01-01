import unittest

from slate_error import aggregate, by_day, parts


def game(i, day, y, opening=False):
    return dict(gid=i, day=day, monday=day, y=y, fallback=opening, Market=.5,
                Day0_short=.25, Day0_expanded=.75)


class SlateErrorTests(unittest.TestCase):
    def setUp(self):
        self.games = [game(1, "a", 1), game(2, "b", 0, True), game(3, "b", 1)]
        self.days = by_day(self.games, 2024, "all")

    def test_singleton(self):
        self.assertEqual(parts([-.5]), dict(individual=.25, cross_game=0, daily_squared=.25))

    def test_opposite_signs(self):
        self.assertEqual(parts([.5, -.5]), dict(individual=.125, cross_game=-.125, daily_squared=0))

    def test_rebuild(self):
        rows = by_day(self.games, 2024, "no_opening")
        self.assertEqual(aggregate(rows, 1, "game")[0]["games"], 2)
        self.assertEqual(aggregate(rows, "all", "date")[0]["daily_squared"], .25)

    def test_weighting(self):
        self.assertEqual(aggregate(self.days, "all", "date")[0]["daily_squared"], .125)
        self.assertEqual(aggregate(self.days, "all", "game")[0]["daily_squared"], .25/3)
        self.assertEqual(aggregate(self.days, "multiple", "game")[0]["cross_game"], -.125)

    def test_week(self):
        r = aggregate(self.days, "all", "date", "b")[1]
        self.assertEqual(r["daily_squared_vs_market"], .3125)
        with self.assertRaises(ValueError):
            aggregate(self.days, "all", "date", "x")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            by_day(self.games*2, 2024, "all")
        with self.assertRaises(ValueError):
            aggregate(self.days[:-1], "all", "date")
        with self.assertRaises(ValueError):
            parts([])
