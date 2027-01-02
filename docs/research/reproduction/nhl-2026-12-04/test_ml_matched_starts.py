import unittest

from ml_matched_starts import compare_day, summarize


def game(gid, group, p, day="2023-11-28"):
    return dict(game=gid, date=day, week=day, block="one", phase="R", season="2023-24",
                group=group, anchor=p, market_fair=0.5, won=1)


class MatchedStartTests(unittest.TestCase):
    def test_equal_dates_and_direction(self):
        d1 = compare_day([game("1", "first", 0.75), game("2", "later", 0.5)], "anchor")
        d2 = compare_day([game(str(i), k, p, "2023-12-05") for i, (k, p) in enumerate(
            [("later", 0.75), ("first", 0.5), ("first", 0.5)])], "anchor")
        self.assertLess(d1["gap_brier"], 0)
        out = summarize([d1, d2])
        self.assertEqual(out["gap_brier"], 0)
        self.assertEqual(out["favor_first_loss"], 1)
        self.assertEqual(out["favor_later_loss"], 1)
        self.assertGreater(summarize([d1, d2], "week", d1["week"])["gap_loss"], 0)
        with self.assertRaises(ValueError):
            summarize([d1, d2], "block", "one")

    def test_missing_group_excluded(self):
        day = compare_day([game("1", "later", 0.6)], "anchor")
        self.assertEqual(day["status"], "MISSING_FIRST")
        self.assertEqual(day["gap_loss"], "")
        with self.assertRaises(ValueError):
            summarize([day])

    def test_duplicate_game(self):
        with self.assertRaises(ValueError):
            compare_day([game("1", "first", 0.6)]*2, "anchor")

    def test_no_cross_date_pairing(self):
        with self.assertRaises(ValueError):
            compare_day([game("1", "first", 0.6), game("2", "later", 0.6, "2023-11-29")], "anchor")

    def test_ties_and_duplicate_date(self):
        day = compare_day([game("1", "first", 0.6), game("2", "later", 0.6)], "anchor")
        self.assertEqual(summarize([day])["ties_brier"], 1)
        with self.assertRaises(ValueError):
            summarize([day, day])

    def test_unresolved_start(self):
        with self.assertRaises(ValueError):
            compare_day([game("1", "unknown", 0.6)], "anchor")
