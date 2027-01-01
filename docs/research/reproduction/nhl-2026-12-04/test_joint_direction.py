from itertools import product
import unittest
from joint_direction import partition


class JointDirection(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(gid=i, day=i, monday="a" if i < 3 else "b", fallback=i == 0,
                          Market=.5, Day0_short=p, Day0_expanded=q, y=1)
                     for i, (p, q) in enumerate(product((.6, .4, .5), repeat=2))]

    def test_all_directions(self):
        rows = partition(self.rows, "full")
        self.assertEqual([r["games"] for r in rows], [1]*9)
        for r in rows:
            for label in ("short", "expanded"):
                expected = {"above": -.09, "below": .11, "equal": 0.}[r[label+"_direction"]]
                self.assertAlmostEqual(r[label+"_gap"], expected)
                self.assertAlmostEqual(r[label+"_contribution"], expected/9)

    def test_cutoffs(self):
        rows = partition(self.rows, "retained", "b")
        self.assertEqual(sum(r["games"] for r in rows), 2)
        self.assertEqual(rows[0]["status"], "NO_GAMES")
        self.assertIsNone(rows[0]["short_gap"])
        self.assertAlmostEqual(rows[1]["expanded_contribution"], .11/2)

    def test_no_rounding(self):
        row = dict(self.rows[-1], Day0_short=.5000000000000001)
        found, = [r for r in partition([row], "full") if r["games"]]
        self.assertEqual((found["short_direction"], found["expanded_direction"]), ("above", "equal"))

    def test_invalid(self):
        for games, sample, week in (([], "full", ""), (self.rows*2, "full", ""),
                                    (self.rows, "other", ""), (self.rows, "full", "c"),
                                    ([dict(self.rows[0], Day0_short=float("nan"))], "full", "")):
            with self.assertRaises(ValueError):
                partition(games, sample, week)
