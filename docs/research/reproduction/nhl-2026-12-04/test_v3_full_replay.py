"""Offline controls for the two recovered V3 boosting specifications and quote audit."""
import unittest
from collections import Counter

import numpy as np
import pandas as pd

from v3_full_replay import BOOST, ERRORS, OFFSET, boosted, compare, ledger, verify_editions


class FullV3ReplayTest(unittest.TestCase):
    def test_no_test_labels_or_overlapping_years(self):
        rng = np.random.default_rng(28)
        x = pd.DataFrame(rng.normal(size=(430, len(OFFSET))), columns=OFFSET)
        x["anchor"] = .49
        train, test = x.iloc[:400].assign(year=2021), x.iloc[400:].assign(year=2022)
        labels = pd.Series(rng.integers(0, 2, len(train)))
        predictions = boosted(train, test, labels)
        self.assertEqual(set(predictions), set(BOOST))
        for p in predictions.values():
            self.assertTrue(((p > 0) & (p < 1)).all())
        self.assertLessEqual(max(abs(predictions["GradientResidual"] - .49)), .12000001)
        with self.assertRaises(AssertionError):
            boosted(train, test.assign(year=2021), labels)

    def test_tolerance_and_nonfinite_rejection(self):
        self.assertEqual(compare(np.array([0., 1e-8]), np.zeros(2))[0], 1)
        with self.assertRaises(AssertionError):
            compare(np.array([np.nan]), np.array([.1]))

    def test_eight_archived_paths(self):
        rows = ledger("v3_full_replay")
        self.assertEqual(len(rows), 32)
        self.assertEqual(sum(int(r["games"]) for r in rows), 44768)
        for year, n in [(2022, 1401), (2023, 1399), (2024, 1398), (2025, 1398)]:
            games = [r for r in rows if int(r["season_end"]) == year]
            self.assertEqual({r["model"] for r in games}, set(BOOST) | set(ERRORS))
            self.assertTrue(all(int(r["games"]) == n for r in games))
        self.assertTrue(all(r["failures"] == "0" and float(r["max_error"]) < 1e-8 for r in rows))
        self.assertEqual(sum(int(r["rounded_failures"] or 0) for r in rows), 8269)

    def test_unselected_captures_and_clock_blocks(self):
        matches = ledger("v3_board_comparison")
        for row in matches:
            if row["matching_prices"]:
                row["matching_prices"] = int(row["matching_prices"])
        verify_editions(matches)
        rows = ledger("v3_exact_pair_clocks")
        self.assertEqual({r["game_id"] for r in rows}, {m["game_id"] for m in matches if m["matching_prices"] == 2})
        self.assertEqual(Counter(r["input_status"] for r in rows),
                         {"CLOCKS_CLEAR_ONLY": 8, "LEAGUE_RESULTS_LATE": 2})
        self.assertEqual({r["game_id"]: r["late_games"] for r in rows if r["late_games"]},
                         {"2022021096": "2022021094", "2023020694": "2023020689 2023020690"})
        self.assertTrue(all(r["forecast_receipt"] == "UNVERIFIED" and r["enrollment"] == "BLOCKED"
                            and r["home_price_id"] != r["away_price_id"] for r in rows))
        next(m for m in matches if m["matching_prices"] == 2)["v3_home"] = "999"
        with self.assertRaises(AssertionError):
            verify_editions(matches)
