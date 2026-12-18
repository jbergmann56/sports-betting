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
