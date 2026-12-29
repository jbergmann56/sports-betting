import unittest

from partial_date_forecast_contracts import read
from v3_ml_validation_check import holm, paired


class HistoricalValidationTest(unittest.TestCase):
    def test_holm_preserves_order_and_caps(self):
        self.assertEqual(holm({"a": .01, "b": .011, "c": .02, "d": .99}),
                         {"a": .04, "b": .04, "c": .04, "d": .99})

    def test_unequal_weeks_preserve_game_weights(self):
        d, low, high, p = paired([1., 1., -1.], ["a", "a", "b"])
        self.assertAlmostEqual(d, 1 / 3)
        self.assertAlmostEqual(low + high, 2 * d)
        self.assertGreater(p, .05)

    def test_seven_historical_contrasts(self):
        records = read("v3_ml_validation_check.csv")
        self.assertEqual(len(records), 8)
        self.assertEqual(records[0]["model"], "MarketAnchor")
        self.assertEqual(records[0]["holm_p"], "")
        self.assertTrue(all(r["games"] == "1398" and r["weeks"] == "38" for r in records))
        for r in records[1:]:
            self.assertAlmostEqual(float(r["delta"]), float(r["log_loss"]) - float(records[0]["log_loss"]))
            self.assertGreaterEqual(float(r["holm_p"]), float(r["p"]))
        self.assertEqual([r["model"] for r in records[1:] if float(r["holm_p"]) < .05], ["BaseStructural"])
        self.assertGreater(float(records[1]["delta"]), 0)
