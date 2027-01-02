import unittest

from historical_brier import DAY, SCORES, compare, components, home_probability, pool


class HistoricalBrierTests(unittest.TestCase):
    def test_away_event(self):
        self.assertEqual(home_probability((.75, 0, .25)), .25)
        for v in ((.5, .1, .4), (.6, 0, .5), (1, 0, 0)):
            with self.assertRaises(ValueError):
                home_probability(v)

    def test_constant(self):
        self.assertEqual(components([.25]*3), dict(brier=.0625, daily_mean_squared=.0625, within=0))

    def test_mixed(self):
        self.assertEqual(components([.5, -.5]), dict(brier=.25, daily_mean_squared=0, within=.25))

    def test_empty(self):
        with self.assertRaises(ValueError):
            components([])

    def test_aggregation(self):
        daily = [dict(model=m, day=day, games=len(e), **components(e))
                 for m in SCORES for day, e in (("a", [.5, -.5]), ("b", [.25]))]
        self.assertEqual(pool(daily, "date")[0]["brier"], .15625)
        self.assertEqual(pool(daily, "game")[0]["brier"], .1875)
        self.assertEqual(pool(daily, "game", "a")[0]["within"], 0)
        with self.assertRaises(ValueError):
            pool(daily, "date", "x")

    def test_paired_sign(self):
        a, b = compare([dict(model=DAY, **components([.5, -.5])),
                        dict(model="other", **components([.25, .25]))])
        self.assertEqual(a["brier_vs_day0"], 0)
        self.assertEqual(b["brier_vs_day0"], -.1875)
        self.assertEqual(b["daily_mean_squared_vs_day0"], .0625)
        self.assertEqual(b["within_vs_day0"], -.25)
