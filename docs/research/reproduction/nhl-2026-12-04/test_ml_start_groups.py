import unittest

from ml_start_groups import classify, score


class StartGroupTests(unittest.TestCase):
    def row(self, gid, stamp):
        return dict(game_id=gid, date="2024-10-10", start_time_utc=stamp)

    def test_earliest_unpriced_game_counts(self):
        games = [self.row("b", "2024-10-11T01:00Z"), self.row("a", "2024-10-10T23:00Z")]
        self.assertEqual(classify(games), {"a": "first", "b": "later"})

    def test_tied_first_instants(self):
        games = [self.row("a", "2024-10-10T20:00-04:00"), self.row("b", "2024-10-11T00:00Z")]
        self.assertEqual(classify(games), {"a": "first", "b": "first"})

    def test_missing_time_blocks_date(self):
        self.assertEqual(classify([self.row("a", ""), self.row("b", "2024-10-11T00:00Z")]),
                         {"a": "unknown", "b": "unknown"})

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            classify([self.row("a", "2024-10-11T00:00Z")]*2)

    def test_ambiguous_clock(self):
        with self.assertRaises(ValueError):
            classify([self.row("a", "2024-10-11T00:00")])

    def test_gap_convention(self):
        g = dict(date="2024-10-10", week="2024-10-07", won=1, phase="P", market_fair=0.5, anchor=0.75)
        row = score([g], "anchor")
        self.assertEqual(row["model_bias"], -0.25)
        self.assertEqual(row["delta_brier"], -0.1875)
        self.assertLess(row["delta_loss"], 0)
        self.assertEqual(row["playoffs"], 1)
