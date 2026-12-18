import csv
import unittest
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


def read(filename):
    with (DATA / filename).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


class ExpandedBoardSelectionTests(unittest.TestCase):
    def test_selection_uses_latest_complete_board_and_frozen_tiebreak(self):
        files = ("wayback_pregame_boards_v1.csv", "wayback_jan16_verified_sides.csv",
                 "wayback_multisport_2022_23_sides.csv", "wayback_2023_25_multisport_sides.csv")
        games = defaultdict(lambda: defaultdict(list))
        for filename in files:
            for row in read(filename):
                key = (row["capture_utc"], row["original_url"], row["book_event_id"])
                games[row["game_id"]][key].append((filename, row))
        selected = read("wayback_pregame_boards_v4_selection.csv")
        self.assertCountEqual([r["game_id"] for r in selected], games.keys())
        for board in selected:
            observations = games[board["game_id"]]
            chosen = min(observations, key=lambda k: (-int(k[0]), k[1], k[2]))
            self.assertEqual(chosen, (board["capture_utc"], board["original_url"], board["book_event_id"]))
            sides = observations[chosen]
            self.assertEqual({(f, r["response_sha256"]) for f, r in sides},
                             {(board["file"], board["response_sha256"])})
            self.assertCountEqual([(r["market"], r["side"]) for _, r in sides],
                                  [(m, s) for m in ("Moneyline", "Puck Line", "Total")
                                   for s in ("OU" if m == "Total" else "AH")])
        self.assertEqual(Counter(r["season"] for r in selected), {"2022-23": 21, "2023-24": 90, "2024-25": 92})

    def test_no_prior_game_is_a_separate_opening_season_state(self):
        schedule = {r["game_id"]: r for r in read("historical_market_recovery_index.csv")}
        added = {r["game_id"] for r in read("wayback_pregame_boards_v4_selection.csv")
                 if r["selection_vs_v3"] == "new_game"}
        timing = read("wayback_v4_added_previous_game_end_times.csv")
        self.assertCountEqual([(r["game_id"], r["side"]) for r in timing],
                              [(g, s) for g in added for s in ("away", "home")])
        for r in timing:
            g = schedule[r["game_id"]]
            team = g[r["side"] + "_abbr"]
            prior = max((p for p in schedule.values() if p["season_label"] == g["season_label"]
                         and p["start_time_utc"] < g["start_time_utc"] and team in (p["away_abbr"], p["home_abbr"])),
                        key=lambda p: p["start_time_utc"], default=None)
            if prior is None:
                self.assertEqual(r["timing"], "NO_PRIOR_IN_SEASON")
                self.assertEqual(r["previous_game_id"], "")
            else:
                self.assertEqual(r["previous_game_id"], prior["game_id"])
                seconds = int(r["seconds_since_end_minute"])
                self.assertEqual(r["timing"], "BEFORE_END" if seconds < 0 else "AFTER_END_MINUTE")
                self.assertFalse(0 <= seconds < 60)
