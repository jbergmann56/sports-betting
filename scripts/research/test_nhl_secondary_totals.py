import csv
import unittest
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


class SecondaryTotalsTests(unittest.TestCase):
    def test_gap_coverage_and_exclusions(self):
        with (DATA / "pre2023_official_result_audit.csv").open(newline="") as f:
            games = {r["game_id"] for r in csv.DictReader(f) if r["game_id"].startswith("2020")}
        with (DATA / "season_end_2021_secondary_totals.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertCountEqual(games, [r["game_id"] for r in rows])
        self.assertCountEqual(range(1, 1904, 2), [int(r["visitor_record_ordinal"]) for r in rows])
        self.assertEqual(Counter(r["status"] for r in rows), {
            "matching_archive_pair": 941, "different_or_missing_original_source": 8,
            "invalid_visitor_price": 1, "score_conflict": 2})
        for r in rows:
            if r["status"] == "matching_archive_pair":
                self.assertGreaterEqual(abs(int(r["visitor_close_price_raw"])), 100)
                self.assertGreaterEqual(abs(int(r["home_close_price_raw"])), 100)
        rejected = [r for r in rows if r["status"] == "invalid_visitor_price"]
        self.assertEqual(rejected[0]["visitor_close_price_raw"], "a100")
