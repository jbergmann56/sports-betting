"""Replay the descriptive Bovada benchmark from the selected board ledger."""
import csv
import unittest
from collections import defaultdict
from pathlib import Path
from statistics import median


def implied(price):
    odds = 100 if price == "EVEN" else int(price)
    return 100 / (100 + odds) if odds > 0 else -odds / (100 - odds)


class SelectedMarketBaseline(unittest.TestCase):
    def test_complete_pairs_and_observed_margins(self):
        pairs = defaultdict(list)
        with Path(__file__).with_name("selected_game_boards.csv").open() as ledger:
            for row in csv.DictReader(ledger):
                pairs[row["game_id"], row["market"]].append(row)
        margins = defaultdict(list)
        integer_totals = 0
        for (_, market), rows in pairs.items():
            self.assertEqual(len(rows), 2)
            self.assertEqual({r["side"] for r in rows}, set("OU" if market == "Total" else "AH"))
            for key in ("market_id", "capture_utc", "response_sha256"):
                self.assertEqual(rows[0][key], rows[1][key])
            if market == "Total":
                self.assertEqual(rows[0]["handicap"], rows[1]["handicap"])
                integer_totals += float(rows[0]["handicap"]).is_integer()
            margins[market].append(100 * (sum(implied(r["american"]) for r in rows) - 1))
        self.assertEqual(integer_totals, 91)
        summary = {m: (len(v), round(min(v), 2), round(median(v), 2), round(max(v), 2))
                   for m, v in margins.items()}
        self.assertEqual(summary, {"Moneyline": (218, 3.37, 3.96, 5.08),
                                   "Puck Line": (218, 3.37, 3.93, 4.76),
                                   "Total": (218, 3.72, 4.66, 4.76)})


if __name__ == "__main__":
    unittest.main()
