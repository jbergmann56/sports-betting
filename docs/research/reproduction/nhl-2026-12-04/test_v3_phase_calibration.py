"""Regression checks for retrospective V3 phase comparisons."""
import unittest
from datetime import date, timedelta

import numpy as np

from v3_phase_calibration import PHASES, calibration, phase, playoff_influence, protocol, summarize


class PhaseCalibrationTests(unittest.TestCase):
    def test_protocol(self):
        protocol()

    def test_recorded_week_boundary_and_postseason(self):
        row = dict(season_end="2024", prediction_fit_through_season="2023", evaluation_status="Forward validation",
                   validation_role="development", game_type="R", is_postseason="0", analysis_week="7",
                   season_week="8", phase=PHASES[0], srs_input_regime="previous_season", date="2023-11-19",
                   feature_cutoff_exclusive="2023-11-19", home_history_through="", away_history_through="2023-11-18")
        self.assertEqual(phase(row), PHASES[0])
        row.update(analysis_week="8", phase=PHASES[1], srs_input_regime="current_season_pregame")
        self.assertEqual(phase(row), PHASES[1])
        row.update(analysis_week="1", phase=PHASES[2], game_type="P", is_postseason="1")
        self.assertEqual(phase(row), PHASES[2])
        for change in (dict(season_end="2025"), dict(prediction_fit_through_season="2024"),
                       dict(home_history_through=row["date"]), dict(validation_role="holdout"),
                       dict(phase=PHASES[1]), dict(is_postseason="0")):
            with self.assertRaises(AssertionError):
                phase({**row, **change})

    def test_known_slope_and_week_sandwich(self):
        # Two covariate values with empirical rates matching forecasts exactly.
        p = np.tile([.25, .75], 4)
        y = [0, 1, 0, 1, 0, 1, 1, 0]
        groups = np.repeat(range(4), 2)
        intercept, (slope, low, high, prob) = calibration(y, p, groups)
        self.assertAlmostEqual(intercept, 0)
        self.assertAlmostEqual(slope, 1)
        self.assertAlmostEqual(prob, 1)
        expected_se = 2 / (1.5 * np.log(3))
        self.assertAlmostEqual(high, 1 + 3.182446305 * expected_se, places=7)
        self.assertAlmostEqual(low, 2 - high)
        repeated = calibration(np.repeat(y, 2), np.repeat(p, 2), np.repeat(groups, 2))
        np.testing.assert_allclose(repeated[1], (slope, low, high, prob))

    def test_unidentified_fit(self):
        self.assertIsNone(calibration([1, 0], [.5, .5], [0, 1]))
        self.assertIsNone(calibration([0, 1], [.3, .7], [0, 1]))
        self.assertIsNone(calibration([0, 0], [.1, .7], [0, 1]))

    def test_comparison_family_and_exclusions(self):
        rows = [((date(2023, 10, 9) + timedelta(days=7*i)).isoformat(), i % 2,
                 .45 + .04 * (i % 3), .47 + .02 * (i % 4),
                 "bet365" if i % 2 else "fanduel", i == 3) for i in range(12)]
        tables = summarize({key: rows for key in PHASES})
        self.assertEqual(len(tables["tests"]), 15)
        self.assertEqual(len(tables["sensitivity"]), 24)
        for r in tables["tests"]:
            self.assertEqual(r["weeks"], 12)
            self.assertGreaterEqual(r["holm"], r["p"])
        s = {r["sample"]: r for r in tables["sensitivity"]}
        self.assertEqual(s["exclude_opening"]["games"], 11)
        self.assertEqual(s["omit_bet365"]["games"], 6)
        self.assertEqual(s["omit_betmgm"]["games"], 12)
        self.assertAlmostEqual(s["all"]["offset"] - s["all"]["market"], s["all"]["delta"])

    def test_incomplete_playoff_sample_rejected(self):
        with self.assertRaises(AssertionError):
            playoff_influence([])
