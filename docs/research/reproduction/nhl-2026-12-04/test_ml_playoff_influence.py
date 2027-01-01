import unittest

from ml_matched_starts import compare_day
from ml_playoff_influence import decompose, numeric


def day(i, phase, p, count=1, week=None):
    rows = [dict(game=str(j), date=str(i), week=str(week or i), block=str(i),
                 phase=phase, season="2023-24", group="first" if j else "later",
                 anchor=p if j else 0.5, market_fair=0.5, won=1) for j in range(count+1)]
    return numeric(compare_day(rows, "anchor"))


class PlayoffInfluenceTests(unittest.TestCase):
    def test_weight_dates(self):
        full, (reg, post), cuts = decompose([day(1, "R", .75, 5), day(2, "R", .5), day(3, "P", .25)])
        self.assertEqual(reg["contribution_brier"], -.1875/3)
        self.assertAlmostEqual(post["contribution_brier"], .3125/3)
        self.assertAlmostEqual(full["gap_brier"], .125/3)
        self.assertEqual(len(cuts), 2)

    def test_whole_week_removal(self):
        _, _, cuts = decompose([day(1, "R", .6), day(2, "R", .7, week=1),
                                day(3, "R", .5), day(4, "P", .8, week=1)])
        self.assertEqual([c["dates"] for c in cuts], [1, 2])
        self.assertEqual(cuts[0]["gap_brier"], 0)
        self.assertFalse(any(c["playoffs"] for c in cuts))

    def test_missing_playoffs(self):
        with self.assertRaises(ValueError):
            decompose([day(1, "R", .6), day(2, "R", .7)])

    def test_bad_phase(self):
        with self.assertRaises(ValueError):
            day(1, "unknown", .5)

    def test_empty_group(self):
        with self.assertRaises(ValueError):
            numeric(dict(day(1, "P", .6), later_n=0))

    def test_no_double_count(self):
        d = day(1, "R", .5)
        with self.assertRaises(ValueError):
            decompose([d, d, day(2, "P", .6)])
