"""Synthetic edge cases plus a frozen, independently published reference."""
import csv
import unittest
from paired_audit import ROOT, anchor, grade, report


class PairedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / "paired.csv").read_bytes()
        cls.data = list(csv.DictReader(cls.raw.decode().splitlines()))

    def test_reference(self):
        metrics = report(self.raw)["week12_three_way"]
        self.assertAlmostEqual(metrics["log_loss"]["market"], 0.8768354323816853, places=12)
        self.assertAlmostEqual(metrics["brier"]["shadow"], 0.5501385966199028, places=12)

    def test_unrecognized_game_set(self):
        with self.assertRaises(ValueError):
            report(self.raw + self.raw.splitlines(True)[1])

    def test_archived_week13_shift(self):
        import json
        receipt = json.loads((ROOT / "parity.json").read_text())
        slopes = {r["game_id"]: r["raw_slope_difference"] for r in receipt["games"]}
        cohort = {r["game_id"]: r for r in self.data if r["week"] == "13"}
        self.assertEqual(set(slopes), set(cohort))
        for key, row in cohort.items():
            from paired_audit import implied
            a, h = [implied(float(row[k])) for k in ("away_odds", "home_odds")]
            result = anchor(float(row["line"]), a/(a+h), slopes[key]*receipt["beta"])
            for observed, col in zip(result, ("p_away", "p_push", "p_home")):
                self.assertAlmostEqual(observed, float(row[col]), places=10)

    def test_refund(self):
        self.assertIsNone(grade(dict(self.data[0], away_margin="-3", line="3",
                                     p_away=".44", p_home=".46", p_push=".10")))

    def test_half_line(self):
        self.assertEqual(anchor(3.5, .51)[1], 0)
        with self.assertRaises(ValueError):
            grade(dict(self.data[0], line="3.5", p_push=".1", p_away=".4", p_home=".5"))

    def test_sides(self):
        import numpy as np
        np.testing.assert_allclose(anchor(7., .48), anchor(-7., .52)[::-1], atol=1e-12)
        self.assertGreater(anchor(7., .5)[1], anchor(6., .5)[1])

    def test_corrupt_price_and_probability(self):
        for invalid in [dict(away_odds="0"), dict(p_home="nan"), dict(p_away="")]:
            with self.assertRaises(ValueError):
                grade(dict(self.data[0], **invalid))


if __name__ == "__main__":
    unittest.main()
