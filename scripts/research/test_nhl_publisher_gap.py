import csv
import unittest
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


def read(file):
    with (DATA / file).open(newline="") as source:
        return list(csv.DictReader(source))


class PublisherGapTests(unittest.TestCase):
    def test_all_games_and_publisher_cells(self):
        records = read("sbro_publisher_gap.csv")
        self.assertCountEqual([r["game_id"] for r in records],
                              [r["game_id"] for r in read("pre2023_official_result_audit.csv")])
        self.assertEqual(len({(r["file"], r["visitor_excel_row"]) for r in records}), 1009)
        mirror = {r["game_id"]: r for r in read("season_end_2021_secondary_totals.csv")}
        for r in records:
            if r["game_id"] in mirror:
                old = mirror[r["game_id"]]
                self.assertEqual(int(r["visitor_excel_row"]), int(old["visitor_record_ordinal"]) + 1)
                self.assertEqual(r["visitor_price_raw"], old["visitor_close_price_raw"])
                self.assertEqual(r["home_price_raw"], old["home_close_price_raw"])
            else:
                self.assertEqual(r["visitor_total"], r["home_total"])
                for key in ("visitor_price_raw", "home_price_raw"):
                    self.assertGreaterEqual(abs(int(r[key])), 100)
        self.assertEqual(Counter(r["result_status"] for r in records), {"match": 1007, "score_conflict": 2})
