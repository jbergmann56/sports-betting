"""Regression checks for ML/PL price selection, orientation and fold coverage."""
import csv
import unittest

from ml_pl_editions_replay import ROOT, exact_distance_check, inputs, odds_band, select_book


class EditionsReplayTest(unittest.TestCase):
    def test_original_rounding_and_exact_tie(self):
        # Middle two observations for 2022020460. The float distances differ.
        rows = [
            dict(book=book, ml_home_open="120", ml_away_open="-145",
                 ml_home_latest=home, ml_away_latest=away,
                 latest_pregame_consistent="1", opening_pair_plausible="1")
            for book, home, away in (("betmgm", "140", "-165"), ("caesars", "150", "-179"))
        ]
        winner, fallback = select_book(rows)
        self.assertFalse(fallback)
        self.assertEqual(winner, "caesars")
        self.assertAlmostEqual(float(exact_distance_check(rows, fallback, winner)), .0168746805)

    def test_opening_when_only_one_latest_survives(self):
        rows = [
            dict(book=book, ml_home_open="-110", ml_away_open="-110",
                 ml_home_latest=home, ml_away_latest=away,
                 latest_pregame_consistent=accepted, opening_pair_plausible="1")
            for book, home, away, accepted in (("betmgm", "-110", "-110", "1"),
                                                ("draftkings", "320", "-400", "0"))
        ]
        self.assertEqual(select_book(rows), ("draftkings", True))

    def test_home_line_and_thresholds(self):
        row = dict(analysis_week="9", game_type="R", pl_away="-1.5",
                   pl_price_home="-245", pl_price_away="205")
        _, fields, line = inputs(row, {"margin_forecast": "-1"}, "PL_price")
        self.assertEqual((fields, line), (("Week 8+ regular", False, 3), 1.5))
        self.assertEqual(odds_band(-150), ("favorite", 1))
        self.assertEqual(odds_band(250), ("dog", 2))

    def test_replayed_cohorts(self):
        with (ROOT / "ml_pl_editions_replay.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 10)
        for market, expected in (("ML", [2681, 6545, 317, 4198, 338, 818]),
                                 ("PL", [2653, 2661, 0, 4198, 312, 0])):
            group = [r for r in rows if r["market"] == market]
            fields = ["original", "v3", "terms_changed", "outcome_rows", "price_rows", "tie_changes"]
            self.assertEqual([sum(int(r[k]) for r in group) for k in fields], expected)
            for row in group:
                self.assertEqual(int(row["original"]) + int(row["added"]), int(row["v3"]))
                for key in ("outcome", "price"):
                    if int(row[key + "_rows"]):
                        self.assertLess(float(row[key + "_max_error"]), 1e-8)
                    else:
                        self.assertEqual(row[key + "_max_error"], "")


if __name__ == "__main__":
    unittest.main()
