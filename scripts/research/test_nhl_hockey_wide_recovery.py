import csv
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


def read(name):
    with (DATA / name).open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


class HockeyWideRecovery(unittest.TestCase):
    def test_two_complete_slates_added_without_game_overlap(self):
        rows = read("jan10_nov14_2024_bovada_sides.csv")
        schedule = {g["game_id"]: g for g in read("historical_market_recovery_index.csv")
                    if g["date"] in ("2024-01-10", "2024-11-14")}
        self.assertEqual(len(schedule), 13)
        self.assertEqual({r["game_id"] for r in rows}, set(schedule))
        prior = read("april14_2025_complete_bovada_sides.csv") + read("wayback_v4_selected_sides.csv")
        self.assertFalse(set(schedule).intersection(r["game_id"] for r in prior))
        self.assertEqual(len(rows), 78)
        self.assertEqual(len({r["price_id"] for r in rows}), 78)
        for gid, game in schedule.items():
            sides = [r for r in rows if r["game_id"] == gid]
            self.assertEqual({(r["market"], r["side"]) for r in sides},
                             {("Moneyline","A"), ("Moneyline","H"), ("Puck Line","A"),
                              ("Puck Line","H"), ("Total","O"), ("Total","U")})
            self.assertEqual({(r["away_abbr"], r["home_abbr"], r["league_start_utc"]) for r in sides},
                             {(game["away_abbr"], game["home_abbr"], game["start_time_utc"])})
