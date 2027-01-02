import unittest

from ml_brier_dates import MARKET, partition, rebuild
from ml_brier_parts import compare


def fixture():
    return [dict(game=str(i), date=d, won=y, anchor=p, season="test", block=d,
                 paired=d=="A", **{MARKET: 0.5})
            for i, (d, y, p) in enumerate([("A", 1, .75), ("A", 0, .25), ("B", 0, .25)])]


class DatePartition(unittest.TestCase):
    def test_equal_game_weights(self):
        row = partition(fixture(), "anchor")
        self.assertEqual((row["dates"], row["singleton_dates"], row["games_multi"]), (2, 1, 2))
        self.assertAlmostEqual(row["within_variance_term"], 1/24)
        self.assertAlmostEqual(row["within_covariance_term"], -1/6)
        self.assertAlmostEqual(row["within_centered_gap"], -1/8)
        self.assertAlmostEqual(row["between_variance_term"], 1/72)
        self.assertAlmostEqual(row["between_covariance_term"], -1/18)

    def test_singletons_only(self):
        row = partition(fixture()[1:], "anchor")
        self.assertEqual(row["games_multi"], 0)
        self.assertEqual(row["within_centered_gap"], 0)

    def test_one_day(self):
        row = partition(fixture()[:2], "anchor")
        self.assertEqual(row["between_centered_gap"], 0)
        self.assertEqual(row["within_centered_gap"], -.1875)

    def test_invalid_games(self):
        games = fixture()
        for sample in ([], games*2, [dict(games[0], date="")], [dict(games[0], won=2)]):
            with self.assertRaises(AssertionError):
                partition(sample, "anchor")

    def test_omission_and_reconciliation(self):
        games = fixture()
        ref = dict(model="anchor", season="test", role="test", sample="all", home_line="all",
                   omitted="B", **compare(games[:2], "anchor"))
        self.assertEqual(rebuild(games, ref)["dates"], 1)
        for k in ("gap", "model_variance", "market_covariance", "centered_gap", "home_wins"):
            with self.assertRaises(AssertionError):
                rebuild(games, {**ref, k: ref[k]+1})

    def test_sign_groups(self):
        games = fixture()
        ref = dict(model="anchor", season="test", role="test", sample="remaining", home_line="+1.5",
                   omitted="", **compare(games[2:], "anchor"))
        self.assertEqual(rebuild(games, ref)["singleton_dates"], 1)
        with self.assertRaises(AssertionError):
            rebuild(games, dict(ref, home_line="-1.5"))
