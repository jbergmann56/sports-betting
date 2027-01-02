import unittest
from decimal import Decimal as D
from itertools import permutations

from publisher_ranks import combine, split


class RankTests(unittest.TestCase):
    def test_same_centered_order(self):
        r = split([(30, 31), (50, 51), (80, 81)])
        self.assertEqual((r["shape"], r["ordering"], r["order_share"]), (0, 0, ""))

    def test_only_spread(self):
        r = split([(30, 40), (70, 60)])
        self.assertEqual((r["within"], r["shape"], r["order_share"]), (100, 100, 0))

    def test_only_order(self):
        r = split([(30, 70), (70, 30)])
        self.assertEqual((r["within"], r["shape"], r["order_share"]), (1600, 0, 1))

    def test_ties_and_minimum(self):
        a, b = [40, 30, 40, 50], [30, 55, 45, 30]
        rows = list(zip(a, b))
        r = split(rows)
        self.assertEqual(r, split(rows[::-1]))
        self.assertEqual(r["shape"], min(sum((x-y)**2 for x, y in zip(a, perm))/D(4)
                                         for perm in permutations(b)))

    def test_pool_then_divide(self):
        a = dict(source="s", day="a", games=2, market=0, **split([(30, 40), (70, 60)]))
        b = dict(source="s", day="b", games=4, market=4, **split([(55, 45), (45, 55)]*2))
        self.assertEqual(combine([a, b], "game")["order_share"], D(2)/3)
        self.assertEqual(combine([a, b], "date")["order_share"], D(".5"))
        self.assertEqual(combine([a, b], "game", "b")["order_share"], 0)

    def test_empty(self):
        with self.assertRaises(ValueError):
            split([])
        with self.assertRaises(ValueError):
            combine([dict(day="a")], "date", "a")
