import unittest
from paired_sides import index, measure


class PairedSides(unittest.TestCase):
    def setUp(self):
        self.game = dict(gid=1, day="d", monday="m", fallback=False, home_y=1, away_y=0,
                         home_market=.6, away_market=.4, home_short=.65, away_short=.42)

    def test_no_repair(self):
        r = measure([self.game], "short")
        self.assertAlmostEqual(r["home_error"], -.35)
        self.assertAlmostEqual(r["away_error"], .42)
        self.assertAlmostEqual(r["sum_error"], .07)
        self.assertAlmostEqual(r["away_gap"], .42**2-.4**2)
        self.assertAlmostEqual(r["home_gap"], .35**2-.4**2)

    def test_opposing_errors(self):
        r = measure([self.game, dict(self.game, gid=2, away_short=.28)], "short")
        self.assertAlmostEqual(r["sum_error"], 0)
        self.assertAlmostEqual(r["mean_abs"], .07)
        self.assertEqual((r["above"], r["below"]), (1, 1))

    def test_reject(self):
        for rows in ([], [self.game]*2, [dict(self.game, away_y=1)], [dict(self.game, away_market=.5)],
                     [dict(self.game, away_short=float("nan"))]):
            with self.assertRaises(ValueError):
                measure(rows, "short")
        with self.assertRaises(KeyError):
            measure([self.game], "expanded")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            index([dict(market="ML", year="2024", side="away", game_id=1)]*2)
