"""Offline controls for the recovered V3 numerical paths."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from partial_date_forecast_contracts import read
from v3_offset_replay import OFFSET, SIMPLE, historical_features, offset, verify_dates


class V3ReplayTest(unittest.TestCase):
    def test_unknown_code_rejected_before_opening(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "different.zip"
            p.write_bytes(b"unverified")
            with self.assertRaisesRegex(ValueError, "Unexpected feature archive"):
                historical_features(p, {}, None)

    def test_history_must_be_previous_game_in_same_season(self):
        m = pd.DataFrame(dict(game_id=[1, 2, 3], date=["2021-01-14", "2021-01-17", "2021-10-15"],
                              season_end=[2021, 2021, 2022], home_abbr=["A", "B", "A"],
                              away_abbr=["B", "A", "B"], home_history_through=["", "2021-01-14", ""],
                              away_history_through=["", "2021-01-14", ""]))
        self.assertEqual(verify_dates(m), 4)
        for wrong in ("2021-01-13", "2021-01-17", "2021-01-18"):
            changed = m.copy()
            changed.loc[1, "away_history_through"] = wrong
            with self.assertRaises(AssertionError):
                verify_dates(changed)
        m.loc[2, "home_history_through"] = "2021-01-17"
        with self.assertRaises(AssertionError):
            verify_dates(m)

    def test_offset_uses_training_scaler_and_ignores_test_labels(self):
        self.assertIn("prior_missing", SIMPLE)
        self.assertNotIn("prior_missing", OFFSET)
        rng = np.random.default_rng(23)
        data = pd.DataFrame(rng.normal(size=(40, len(OFFSET))), columns=OFFSET)
        labels = rng.integers(0, 2, 36)
        first, _ = offset(data.iloc[:36], labels, data.iloc[36:].assign(home_win=0))
        changed = data.iloc[36:].copy()
        changed.iloc[1:] *= 8
        second, _ = offset(data.iloc[:36], labels, changed.assign(home_win=1))
        self.assertAlmostEqual(first[0], second[0], places=13)

    def test_training_counts_and_strict_parity(self):
        rows = read("v3_offset_replay.csv")
        self.assertEqual([int(r["season_end"]) for r in rows], [2022, 2023, 2024, 2025])
        self.assertEqual([int(r["structural_train"]) for r in rows], [2152, 3553, 4953, 6353])
        self.assertEqual([int(r["paired_train"]) for r in rows], [949, 2350, 3749, 5147])
        self.assertEqual(sum(int(r["predictions_per_path"]) for r in rows), 5596)
        for r in rows:
            self.assertEqual(int(r["fit_through"]) + 1, int(r["season_end"]))
            self.assertEqual(int(r["feature_columns"]), 30)
            for path in ("feature", "OffsetLinear", "BaseStructural", "MarketIsotonic", "MarketPlatt"):
                self.assertLess(float(r[path + "_max_error"]), 1e-8)
