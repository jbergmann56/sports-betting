import unittest

from ml_date_ranking import MARKET, EMPTY, by_date, aggregate


def game(i, day, win, p, q):
    return dict(game=i, date=day, won=win, block=day, anchor=p, **{MARKET: q})


def fixture():
    return [game(1, "A", 1, .7, .4), game(2, "A", 0, .4, .4),
            game(3, "A", 0, .6, .7), game(4, "B", 0, .6, .4),
            game(5, "B", 1, .3, .9), game(6, "C", 1, .8, .7)]


def score(games):
    return aggregate(by_date(games, "anchor"))


class Ranking(unittest.TestCase):
    def test_weighting(self):
        row = score(fixture())
        self.assertEqual((row["pairs"], row["games_used"], row["excluded_dates"]), (3, 5, 1))
        self.assertAlmostEqual(row["pair_model"], 2/3)
        self.assertEqual(row["date_model"], .5)
        self.assertAlmostEqual(row["pair_gap"], 1/6)
        self.assertEqual(row["date_gap"], -.125)

    def test_half_ties(self):
        row = score(fixture()[:3])
        self.assertEqual(row["market_ties"], 1)
        self.assertEqual(row["pair_market"], .25)

    def test_no_cross_date_pairs(self):
        games = fixture()
        for subset in ([], games[1:3], [games[0], games[3]], games[-1:]):
            row = score(subset)
            self.assertEqual(row["status"], EMPTY)
            self.assertEqual(row["games_used"], 0)
            self.assertEqual((row["pair_gap"], row["date_market"]), ("", ""))

    def test_all_cross_outcome_pairs(self):
        games = fixture()[:3] + [game(7, "A", 1, .4, .7)]
        row = score(games)
        self.assertEqual((row["pairs"], row["model_ties"], row["model_correct"]), (4, 1, 2))
        self.assertEqual(score(games[::-1]), row)

    def test_invalid_data(self):
        games = fixture()
        for subset in (games*2, [dict(games[0], won=2)], [dict(games[0], anchor=0)]):
            with self.assertRaises(AssertionError):
                score(subset)
        with self.assertRaises(ValueError):
            score([games[0], dict(games[1], block="B")])

    def test_monotone_date_shift(self):
        games = fixture()
        shifted = [dict(g, anchor=g["anchor"]**2 if g["date"] == "A" else g["anchor"]/2)
                   for g in games]
        self.assertEqual(score(shifted), score(games))
