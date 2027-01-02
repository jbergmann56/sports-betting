import unittest

from kelly_pair_weights import weigh, reconcile
from test_kelly_cross_game import game


class WeightTests(unittest.TestCase):
    def setUp(self):
        self.rows = [game(1, .5), game(2, -.5)] + [game(i, .5, "b", "j", "y") for i in range(3, 6)]

    def test_pair_average(self):
        r, days = weigh(self.rows, "all")
        self.assertEqual(r["anchor_raw_date"], 0)
        self.assertEqual(r["anchor_raw_pair"], .125)
        self.assertEqual(sum(d["anchor_raw_shift"] for d in days), .125)
        self.assertEqual(r["market_fair_raw_pair"], .125/4)

    def test_cut_center(self):
        r, _ = weigh(self.rows, "all", "x")
        self.assertEqual(r["anchor_mean_error"], .5)
        self.assertEqual(r["anchor_centered_pair"], 0)

    def test_no_partner(self):
        r, days = weigh(self.rows+[game(6, -.9, "c", "z", "w")], "regular")
        self.assertEqual((r["eligible"], r["dates"], days[-1]["date_weight"]), (5, 2, 0))
        self.assertEqual(days[-1]["anchor_centered_shift"], 0)

    def test_playoff_contribution(self):
        for g in self.rows[:2]:
            g["phase"] = "P"
        full, days = weigh(self.rows, "all")
        regular, _ = weigh(self.rows, "regular")
        reconcile(full, regular, days)
        self.assertEqual(days[0]["anchor_raw_date_playoff"], -.25)
        self.assertEqual(days[0]["anchor_raw_pair_playoff"], -.125)
        self.assertEqual(regular["anchor_centered_pair"], 0)

    def test_no_regular(self):
        with self.assertRaises(ValueError):
            weigh([dict(g, phase="P") for g in self.rows], "regular")

    def test_top_tie(self):
        r, _ = weigh(self.rows+[game(6, .2, "c"), game(7, .4, "c")], "all")
        self.assertEqual((r["busiest"], r["top_share"]), ("b|a", .8))
