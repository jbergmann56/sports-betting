import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"))
from week8_contracts import paired_contracts


class Week8ContractsTest(unittest.TestCase):
    def setUp(self):
        self.date = "2026-12-15"
        self.native = [dict(family="OU", matchup="A @ H", handicap="6", selection=side,
                            event_id="g", model="archived", probability_win=win,
                            probability_lose=loss, probability_push=".2")
                       for side, win, loss in [("Over", ".5", ".3"), ("Under", ".3", ".5")]]
        self.display = [dict(game="A @ H", market="OU", selection=r["selection"], line="6",
                             forecast_version="archived", p_win=r["probability_win"], p_push=".2")
                        for r in self.native]
        self.ref = [dict(game_id="g", date=self.date, market="OU", selection="Over", line="6",
                         model="NHL-OU-DAY0-V1-2026-10-25", model_p_win=".4",
                         model_p_loss=".45", model_p_push=".15")]
        self.results = [dict(date=self.date, away="A", home="H", away_goals="2", home_goals="4",
                             source="https://api-web.nhle.com/v1/score/" + self.date)]

    def evaluate(self):
        return paired_contracts(self.native, self.display, self.ref, self.results, self.date)

    def test_push_counted_once(self):
        [row] = self.evaluate()
        self.assertEqual(row[3], 2)
        self.assertAlmostEqual(row[4], .98)

    def test_mismatched_delivered_line(self):
        self.display[1]["line"] = "6.5"
        with self.assertRaises(AssertionError):
            self.evaluate()
