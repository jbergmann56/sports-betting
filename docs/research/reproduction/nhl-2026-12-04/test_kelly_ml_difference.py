import unittest

from kelly_ml_difference import check, decompose, terms
from test_kelly_cross_game import game


class DifferenceTests(unittest.TestCase):
    def test_identical(self):
        g = dict(anchor=-.25, market_fair=-.25)
        self.assertEqual(terms(g, g)["difference"], 0)

    def test_opposite(self):
        a, b = game(1, .5), game(2, -.5)
        self.assertEqual(terms(a, b), terms(b, a))
        self.assertEqual(terms(a, b), dict(anchor=-.25, market=-.0625, difference=-.1875,
                                           disagreement=-.0625, cross=-.125))

    def test_one_difference(self):
        a = dict(anchor=-.5, market_fair=-.5)
        r = terms(a, game(1, .5))
        self.assertEqual((r["cross"], r["disagreement"]), (-.125, 0))

    def test_weights(self):
        rows = [game(1, -.5), game(2, .5)] + [game(i, .5, "b") for i in (3, 4, 5)]
        r, _ = decompose(rows+[game(6, .9, "b", "other")])
        self.assertEqual((r["pairs"], r["eligible"]), (4, 5))
        self.assertEqual((r["difference_date"], r["difference_pair"]), (0, .09375))

    def test_link_and_phase(self):
        rows = [game(i+j, .5, day) for j, day in [(0, "a"), (2, "b")] for i in (1, 2)]
        rows.extend(dict(game(i, -.5, "c", "z", "y"), phase="P") for i in (5, 6))
        self.assertEqual(decompose(rows, omitted="x")[0]["pairs"], 1)
        self.assertEqual(decompose(rows, "regular")[0]["pairs"], 2)

    def test_mismatch(self):
        bad = terms(game(1, .5), game(2, .5))
        bad["cross"] *= -1
        with self.assertRaises(ValueError):
            check(bad)
