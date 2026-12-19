import csv
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"
spec = importlib.util.spec_from_file_location("coverage_audit", ROOT / "wayback_v4_slate_coverage.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class SlateCoverageTests(unittest.TestCase):
    def test_date_ledger_reproduces_all_schedule_rows(self):
        calculated = audit.summarize(audit.read("historical_market_recovery_index.csv"),
                                     audit.read("wayback_pregame_boards_v4_selection.csv"))
        with (ROOT / "wayback_v4_slate_coverage.csv").open(newline="") as stream:
            stored = csv.reader(stream)
            next(stored)
            self.assertEqual(list(stored), [list(map(str, r)) for r in calculated])

    def test_later_game_captured_after_first_start(self):
        schedule = [dict(season_label="S", date="2024-01-01", game_id=str(hour),
                         start_time_utc=f"2024-01-02T0{hour}:00:00Z") for hour in (1, 3)]
        selected = [dict(season="S", game_id=str(hour), original_url="url", response_sha256="digest",
                         capture_utc=f"202401020{hour-1}0000") for hour in (1, 3)]
        [row] = audit.summarize(schedule, selected)
        self.assertEqual(row, ("S", "2024-01-01", 2, 2, 1, 2, 1, 0))
