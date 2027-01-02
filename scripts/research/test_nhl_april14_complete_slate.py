import csv
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


class AprilSlate(unittest.TestCase):
    def test_complete_pre_first_start_board(self):
        with (DATA / "april14_2025_complete_bovada_sides.csv").open() as stream:
            sides = list(csv.DictReader(stream))
        with (DATA / "historical_market_recovery_index.csv").open() as stream:
            schedule = {r["game_id"]: r for r in csv.DictReader(stream) if r["date"] == "2025-04-14"}
        self.assertEqual(len(schedule), 6)
        self.assertEqual(set(schedule), {r["game_id"] for r in sides})
        expected = {("Moneyline", "A"), ("Moneyline", "H"), ("Puck Line", "A"),
                    ("Puck Line", "H"), ("Total", "O"), ("Total", "U")}
        self.assertEqual(len(sides), 36)
        self.assertEqual(len({r["price_id"] for r in sides}), 36)
        self.assertEqual({r["capture_utc"] for r in sides}, {"20250414070609"})
        self.assertEqual({r["response_sha256"] for r in sides},
                         {"343a323da49096cf1f48e25005cdb98fd3c0c2288650c6ce45b5d939f0f5ad70"})
        self.assertEqual(min(g["start_time_utc"] for g in schedule.values()), "2025-04-14T23:00:00Z")
        for game, g in schedule.items():
            rows = [r for r in sides if r["game_id"] == game]
            self.assertEqual({(r["market"], r["side"]) for r in rows}, expected)
            self.assertEqual({(r["away_abbr"], r["home_abbr"], r["league_start_utc"]) for r in rows},
                             {(g["away_abbr"], g["home_abbr"], g["start_time_utc"])})
