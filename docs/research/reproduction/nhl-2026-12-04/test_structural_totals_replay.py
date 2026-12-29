"""Regression checks for temporal isolation and market-specific eligibility."""
import csv
import unittest
from collections import Counter

import numpy as np

from structural_totals_replay import ROOT, total_forecasts, training_frame


class StructuralTotalsTest(unittest.TestCase):
    def test_target_score_enters_only_later_form(self):
        games = [
            dict(game_id=i, season=2024, game_type="R", game_state="OFF",
                 game_time=f"2024-01-0{i}T22:00:00Z", home_team_abbr="A",
                 away_team_abbr="B", home_score=i, away_score=0)
            for i in (1, 2, 3)
        ]
        weeks = {1: 8, 2: 8, 3: 8}
        before = training_frame(games, weeks)
        games[1]["home_score"] = 10
        after = training_frame(games, weeks)
        self.assertEqual(before[1][3], after[1][3])
        self.assertNotEqual(before[2][3], after[2][3])

    def test_test_year_scores_cannot_change_predictions(self):
        seasons = np.repeat(np.arange(2020, 2026), 20)
        rng = np.random.default_rng(23)
        inputs = rng.normal(size=(len(seasons), 6))
        goals = rng.poisson(6, len(seasons))
        before = total_forecasts(inputs, goals, seasons)
        goals[seasons == 2025] += 8
        after = total_forecasts(inputs, goals, seasons)
        for original, changed in zip(before, after):
            np.testing.assert_array_equal(original, changed)

    def test_published_contracts(self):
        with (ROOT / "structural_totals_timing.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        with (ROOT / "league_srs_clock.csv").open() as stream:
            matched = {r["game_id"]: r for r in csv.DictReader(stream) if "OU" in r["matches"].split()}
        self.assertEqual(len(rows), 83)
        self.assertEqual(set(matched), {r["game_id"] for r in rows})
        for row in rows:
            old = matched[row["game_id"]]
            self.assertEqual(row["capture_utc"], old["capture_utc"])
            self.assertEqual(row["structural_clock_pass"], old["team_clock_pass"])
            self.assertEqual(row["common_clock_pass"] == "1",
                             old["team_clock_pass"] == "1" and not old["late_games"])
            self.assertLess(float(row["absolute_replay_error"]), 1e-8)
        for key, counts in (("structural_clock_pass", (10, 41, 27)), ("common_clock_pass", (7, 31, 26))):
            by_year = Counter(r["season_end"] for r in rows if r[key] == "1")
            self.assertEqual(by_year, dict(zip(("2023", "2024", "2025"), counts)))


if __name__ == "__main__":
    unittest.main()
