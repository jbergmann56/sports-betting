"""Guard push treatment, sparse-cell backoff and exact-price cohort identity."""
import csv
import unittest

from price_totals_replay import ROOT, implied, push_mass
from structural_totals_replay import residual_adjustment


class PriceTotalsTest(unittest.TestCase):
    def test_conditional_anchor_and_push(self):
        over, under = implied(-122), implied(102)
        self.assertAlmostEqual(over / (over + under), .5260865853)
        self.assertEqual(push_mass(6.5, 6.2, 2.3), 0)
        self.assertAlmostEqual(sum(push_mass(float(line), 6.2, 2.3) for line in range(41)), 1)

    def test_sparse_leaf_uses_parent_at_49_and_leaf_at_50(self):
        errors = {(): [0.] * 100, ("early",): [.1] * 100,
                  ("early", 1): [-.1] * 49}
        count, shift = residual_adjustment(errors, ("early", 1))
        self.assertEqual(count, 100)
        self.assertAlmostEqual(shift, .05)
        errors["early", 1].append(-.1)
        count, shift = residual_adjustment(errors, ("early", 1))
        self.assertEqual(count, 50)
        self.assertAlmostEqual(shift, 0.)

    def test_clock_screen_and_probability_parity(self):
        with (ROOT / "price_totals_timing.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 10)
        self.assertEqual(len({r["game_id"] for r in rows}), 10)
        survivors = {r["game_id"] for r in rows if r["team_clock_pass"] == "1"}
        self.assertEqual(survivors, {"2024020005", "2024020007", "2024020019", "2024020020"})
        for row in rows:
            self.assertEqual((row["week"], row["week_origin"]), ("1", "recorded_source_week"))
            self.assertEqual(row["evidence"], "360")
            self.assertAlmostEqual(float(row["shift"]), -.0177591023)
            self.assertEqual(float(row["push_probability"]) > 0, float(row["line"]).is_integer())
            self.assertLess(max(float(row[k]) for k in ("probability_error", "push_error")), 1e-8)


if __name__ == "__main__":
    unittest.main()
