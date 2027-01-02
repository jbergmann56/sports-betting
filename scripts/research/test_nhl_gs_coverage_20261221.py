import unittest
from nhl_gs_coverage_20261221 import analyze, sensitivity, pinned, PINS


class CoverageTest(unittest.TestCase):
    def test_extrema(self):
        rows = analyze()["rows"]
        self.assertEqual([r["scenarios"] for r in rows], [5, 10, 10, 5, 1])
        self.assertEqual([r["max_margin"] for r in rows], [2, 3, 4, 1, -3])
        self.assertEqual([r["away_above"] for r in rows], [0, 2, 1, 0, 0])

    def test_identity_and_finality(self):
        games = pinned(next(iter(PINS)))["games"]
        for bad in (games[:-1], games[:-1]+games[:1], games[:-1]+[dict(games[-1], status="Live")]):
            with self.assertRaises(ValueError):
                sensitivity(bad)

    def test_threshold(self):
        games = [dict(id=i, away_goals=1, home_goals=0, status="Final")
                 for i in range(2026020180, 2026020185)]
        self.assertEqual([r["away_above"] for r in sensitivity(games)], [0, 0, 10, 5, 1])
