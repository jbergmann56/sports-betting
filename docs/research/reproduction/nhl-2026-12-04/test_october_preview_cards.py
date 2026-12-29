"""Validate the secondary-only publisher scope and the workbook line rule."""
import unittest
from collections import Counter, defaultdict
from datetime import datetime

from partial_date_forecast_contracts import read


class OctoberCardsTest(unittest.TestCase):
    def test_slate_and_cutoffs(self):
        cards = read("october_preview_cards.csv")
        self.assertEqual(Counter(r["date"] for r in cards),
                         {"2024-10-14": 6, "2024-10-15": 9, "2024-10-23": 1})
        for field in ("game_id", "publisher_id", "sha256"):
            self.assertEqual(len({r[field] for r in cards}), 16)
        clocks = Counter()
        for row in cards:
            self.assertEqual(row["status"], "SECONDARY_ONLY")
            start = datetime.fromisoformat(row["start_utc"])
            self.assertGreater(datetime.fromisoformat(row["received_utc"]), start)
            for kind in ("article", "card"):
                before = datetime.fromisoformat(row[kind + "_utc"]) < start
                self.assertEqual(int(row[kind + "_before_start"]), int(before))
            clocks[row["card_before_start"], row["article_before_start"]] += 1
        self.assertEqual(clocks, {("1", "1"): 10, ("0", "1"): 2, ("1", "0"): 4})

    def test_workbook_comparisons(self):
        cards = read("october_preview_cards.csv")
        for field in ("pl_comparison", "total_comparison"):
            self.assertEqual(Counter(r[field] for r in cards), {"DIFFERENT": 12, "NO_WORKBOOK_PAIR": 4})
        self.assertEqual([r["game_id"] for r in cards if r["ml_comparison"] == "EXACT"], ["2024020108"])
        self.assertEqual(sum(r["pl_comparison"] == "DIFFERENT" and r["card_before_start"] == "1"
                             and r["article_before_start"] == "1" for r in cards), 7)

    def test_moneyline_rule_against_observed_handicaps(self):
        boards = defaultdict(dict)
        for row in read("selected_game_boards.csv"):
            if row["side"] == "A":
                boards[row["game_id"]][row["market"]] = row
        self.assertEqual(len(boards), 218)
        misses = set()
        for game_id, markets in boards.items():
            ml = markets["Moneyline"]
            pl = markets["Puck Line"]
            for field in ("capture_utc", "response_sha256", "book_event_id"):
                self.assertEqual(ml[field], pl[field])
            price = 100 if ml["american"] == "EVEN" else int(ml["american"])
            inferred = 1.5 if price >= -110 else -1.5
            if inferred != float(pl["handicap"]):
                misses.add(game_id)
        self.assertEqual(misses, {"2023030113", "2024020010", "2024020708", "2024021289"})


if __name__ == "__main__":
    unittest.main()
