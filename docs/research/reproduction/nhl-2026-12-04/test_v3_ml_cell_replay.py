"""Regression checks for the historical October 7 ML edition only."""
import unittest
from collections import Counter

from partial_date_forecast_contracts import read
from v3_ml_cell_replay import band, evidence, terms


class V3MoneylineTest(unittest.TestCase):
    def test_historical_boundaries(self):
        self.assertEqual(band(-150), "Favorite -100 to -149")
        self.assertEqual(band(-250), "Favorite -150 to -249")
        self.assertEqual(band(-151), band(-250))
        self.assertNotEqual(band(-251), band(-250))
        self.assertNotEqual(band(149), band(150))
        self.assertNotEqual(band(249), band(250))
        self.assertEqual(terms("Playoffs", -110, -110)[1][1], "Home favorite")
        with self.assertRaises(ValueError):
            band(90)

    def test_backoff_and_shrinkage(self):
        key = ("phase", "role", "band")
        data = {(): [0.] * 200, key[:1]: [.125] * 125, key[:2]: [.25] * 75, key: [.25] * 74}
        prefix, n, shift = evidence(data, key)
        self.assertEqual((prefix, n), (key[:2], 75))
        self.assertAlmostEqual(shift, (75 * .25 + 125 * .0625) / 200)
        data[key].append(.25)
        self.assertEqual(evidence(data, key)[:2], (key, 75))

    def test_annual_replay(self):
        rows = read("v3_ml_cell_replay.csv")
        self.assertEqual([int(r["forecasts"]) for r in rows], [0, 1401, 1399, 1398, 1398])
        self.assertEqual(sum(int(r["rows"]) for r in rows), 6545)
        self.assertEqual(sum(int(r["boundary_rows"]) for r in rows), 222)
        for field in ("anchor_error", "segment_error"):
            self.assertEqual(rows[0][field], "")
            self.assertLess(max(float(r[field]) for r in rows[1:]), 5e-11)

    def test_coverage_and_disagreements(self):
        boards = read("v3_board_comparison.csv")
        self.assertEqual(len(boards), 218)
        keys = {(r["game_id"], r["response_sha256"], r["book_event_id"], r["capture_utc"])
                for r in read("selected_game_boards.csv")}
        self.assertEqual(keys, {(r["game_id"], r["response_sha256"], r["book_event_id"], r["capture_utc"])
                                for r in boards})
        self.assertEqual(Counter(r["matching_prices"] for r in boards), {"": 1, "0": 172, "1": 35, "2": 10})
        self.assertEqual([r["game_id"] for r in boards if r["status"] == "NO_V3_ROW"], ["2023020691"])
        misses = [r for r in boards if r["formula_disagrees"] == "1"]
        self.assertEqual(len(misses), 4)
        self.assertTrue(all(r["original_pl"] == r["v3_pl"] == "0" for r in misses))
        self.assertEqual(Counter(r["role"] for r in boards if r["cell_change"] == "1"),
                         {"development": 14, "holdout_2025": 20})
        for r in boards:
            if r["status"] == "NO_V3_ROW":
                self.assertEqual(r["cell_change"], "")
                continue
            self.assertEqual(r["status"], "SOURCE_COMPARISON_ONLY")
            if r["matching_prices"] == "2":
                self.assertEqual(r["cell_change"], "0")


if __name__ == "__main__":
    unittest.main()
