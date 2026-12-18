import csv
from datetime import datetime
from pathlib import Path
import unittest


class PreviousGameTimingTests(unittest.TestCase):
    def test_frozen_board_coverage_and_end_minute_classification(self):
        folder = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"
        with (folder / "wayback_pregame_boards_v1.csv").open() as source:
            captures = {row["game_id"]: row["capture_utc"] for row in csv.DictReader(source)}
        with (folder / "wayback_v1_previous_game_end_times.csv").open() as source:
            rows = list(csv.DictReader(source))
        expected = {(game, side) for game in captures for side in ("home", "away")}
        self.assertCountEqual([(row["game_id"], row["side"]) for row in rows], expected)
        conflicts = set()
        for row in rows:
            capture = datetime.fromisoformat(row["capture_utc"])
            self.assertEqual(capture.strftime("%Y%m%d%H%M%S"), captures[row["game_id"]])
            delta = (capture - datetime.fromisoformat(row["end_minute_utc"])).total_seconds()
            self.assertEqual(delta, int(row["seconds_since_end_minute"]))
            if delta < 0:
                conflicts.add(row["team"])
                self.assertEqual(row["timing"], "BEFORE_END")
            else:
                self.assertGreaterEqual(delta, 60)
                self.assertEqual(row["timing"], "AFTER_END_MINUTE")
        self.assertEqual(conflicts, {"MTL", "BUF", "TOR", "CBJ", "STL"})

    def test_additional_boards_prior_game_and_capture_times(self):
        folder = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"

        def read(filename):
            with (folder / filename).open(newline="", encoding="utf-8") as source:
                return list(csv.DictReader(source))

        quotes = {r["game_id"]: r["capture_utc"] for r in read("wayback_jan16_verified_sides.csv")}
        games = {r["game_id"]: r for r in read("historical_market_recovery_index.csv")}
        audit = read("wayback_jan16_previous_game_end_times.csv")
        self.assertCountEqual([(r["game_id"], r["side"]) for r in audit],
                              [(g, s) for g in quotes for s in ("away", "home")])
        for r in audit:
            target = games[r["game_id"]]
            team = target[r["side"] + "_abbr"]
            self.assertEqual(team, r["team"])
            previous = max((g for g in games.values() if g["season_label"] == target["season_label"]
                            and team in (g["away_abbr"], g["home_abbr"])
                            and g["start_time_utc"] < target["start_time_utc"]), key=lambda g: g["start_time_utc"])
            self.assertEqual(previous["game_id"], r["previous_game_id"])
            capture = datetime.fromisoformat(r["capture_utc"])
            self.assertEqual(capture.strftime("%Y%m%d%H%M%S"), quotes[r["game_id"]])
            seconds = (capture - datetime.fromisoformat(r["end_minute_utc"])).total_seconds()
            self.assertEqual(seconds, int(r["seconds_since_end_minute"]))
            self.assertGreaterEqual(seconds, 60)
            self.assertEqual(r["timing"], "AFTER_END_MINUTE")
