import csv
from pathlib import Path
import unittest

import ml_team_weights as mw


class WeightTests(unittest.TestCase):
    def test_split_appearances(self):
        self.assertEqual(mw.weights({1: "AB", 2: "AC", 3: "BC", 4: "DE"}),
                         {1: .2, 2: .2, 3: .2, 4: .4})

    def test_home_away_consistency(self):
        self.assertEqual(mw.weights({1: "AB", 2: "CA"}), mw.weights({1: "BA", 2: "AC"}))

    def test_invalid(self):
        for games in ({}, {1: "AA"}, {2: "ABB"}):
            with self.assertRaises(ValueError):
                mw.weights(games)

    def test_reconstruction(self):
        with Path(__file__).with_name("side_audit.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            for k in ("away_brier", "away_log"):
                r[k] = float(r[k])
        with self.assertRaises(ValueError):
            mw.compute(rows[:-1])
        detail, results = mw.compute(rows)
        self.assertEqual((len(detail), len(results)), (174, 6))
        for x in results:
            group = [r for r in detail if (r["metric"], r["model"]) == (x["metric"], x["model"])]
            self.assertEqual(sum(r["games"] for r in group), 44)
            self.assertAlmostEqual(sum(r["games"]*r["gap"] for r in group)/44, x["equal_games"])
            self.assertAlmostEqual(sum(r["gap"] for r in group)/29, x["equal_teams"])
