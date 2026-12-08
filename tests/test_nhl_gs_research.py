"""Offline regression checks for Grand Salami research; no source data required."""
import csv
import importlib.util
import math
import tempfile
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-gs-2026-11-29/compare_residual_models.py")
spec = importlib.util.spec_from_file_location("nhl_gs_proxy_research", SCRIPT)
gs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gs)


class TestNHLGrandSalamiProxy(unittest.TestCase):
    def test_half_point_no_push(self):
        below = sum(math.exp(-6)*6**i/math.factorial(i) for i in range(6))
        self.assertAlmostEqual(gs.poisson_conditional_over(6, 5.5), 1-below, places=10)

    def test_integer_push_excluded(self):
        below = sum(math.exp(-6)*6**i/math.factorial(i) for i in range(6))
        push = math.exp(-6)*6**6/math.factorial(6)
        expected = (1-below-push)/(1-push)
        self.assertAlmostEqual(gs.poisson_conditional_over(6, 6), expected, places=10)

    def test_future_season_does_not_leak_into_past(self):
        rows = [
            dict(season=y, date=gs.date(y, 1, i+1), bucket="4-6",
                 games=5, residual=(3 if i%2 else -2), goals=(33 if i%2 else 28),
                 line=30., weight=1.)
            for y in range(2021, 2026) for i in range(6)
        ]
        before = gs.evaluate(rows)["seasons"][2]
        changed = [dict(r, residual=-r["residual"]) if r["season"] == 2025 else r
                   for r in rows]
        self.assertEqual(before, gs.evaluate(changed)["seasons"][2])

    def test_same_season_training_rejected(self):
        r = dict(season=2024, date=gs.date(2024, 1, 1), bucket="4-6",
                 games=5, residual=1., goals=31., line=30., weight=1.)
        with self.assertRaises(ValueError):
            gs.evaluate_season([r], [r], 2024)

    def test_bom_handling_and_postseason_exclusion(self):
        with tempfile.TemporaryDirectory() as temp:
            filename = Path(temp) / "input.csv"
            fields = ["season_end", "date", "phase", "games", "slate_bucket",
                      "actual_goals", "sum_individual_totals", "daily_residual",
                      "mean_market_weight"]
            with filename.open("w", encoding="utf-8-sig", newline="") as fh:
                writer = csv.DictWriter(fh, fieldnames=fields)
                writer.writeheader()
                for phase, day in [("regular", "2021-01-13"),
                                   ("postseason", "2021-05-20")]:
                    writer.writerow(dict(season_end=2021, date=day, phase=phase,
                                         games=5, slate_bucket="4-6", actual_goals=32,
                                         sum_individual_totals=31, daily_residual=1,
                                         mean_market_weight=.8))
            self.assertEqual(len(gs.load(filename)), 1)

    def test_bad_residual_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            filename = Path(temp) / "bad.csv"
            filename.write_text(
                "season_end,date,phase,games,slate_bucket,actual_goals,"
                "sum_individual_totals,daily_residual,mean_market_weight\n"
                "2021,2021-01-13,regular,5,4-6,30,31,0,0.8\n")
            with self.assertRaises(ValueError):
                gs.load(filename)


if __name__ == "__main__":
    unittest.main()
