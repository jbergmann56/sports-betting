import csv
import math
import unittest
from datetime import date
from pathlib import Path

from scipy.stats import poisson

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


def read(name):
    with (DATA / name).open(newline="") as source:
        return list(csv.DictReader(source))


class DirectForecastEvidenceTests(unittest.TestCase):
    def test_matched_board_and_training_cutoffs(self):
        forecasts = read("gs_direct_forecast_comparison.csv")
        boards = [r for r in read("grand_salami_archived_total_line_comparison.csv") if r["phase"] == "R"]
        self.assertEqual((len(boards), len(forecasts)), (8, 40))
        for board in boards:
            day = date.fromisoformat(board["slate_date"])
            cutoff = date(day.year - int(day.month < 7), 7, 1)
            matched = [r for r in forecasts if r["date"] == day.isoformat()]
            self.assertCountEqual([r["model"] for r in matched],
                                  ["V14_reference", "split", "parity", "market_sum_Poisson", "market_no_vig"])
            for r in matched:
                self.assertLess(date.fromisoformat(r["last_training_date"]), cutoff)
                self.assertEqual(r["event_id"], board["aggregate_event_id"])
                self.assertEqual((r["sum"], r["direct"]), (board["constituent_line_sum"], board["direct_total"]))
                probabilities = [float(r[key]) for key in ("p_over", "p_under", "p_push")]
                self.assertAlmostEqual(sum(probabilities), 1, places=8)
                self.assertTrue(all(0 <= p <= 1 for p in probabilities))
                if r["model"] == "V14_reference":
                    self.assertGreater(probabilities[2], 0)
                else:
                    self.assertEqual(probabilities[2], 0)
                if r["model"] == "market_sum_Poisson":
                    self.assertAlmostEqual(probabilities[0], 1 - poisson.cdf(math.floor(float(r["direct"])),
                                                                            float(r["sum"])), places=8)
