import unittest
from gambling.betsheets.ncaafb.r13_scoring_coverage import audit, classify, WITHHELD


def row(**changes):
    return dict(production="NO", ev="", conditional_ev="", status="unknown",
                model_version="model", market="Spread") | changes


class CoverageTests(unittest.TestCase):
    def test_zero_and_negative_are_scored(self):
        for value in ("0", 0, "-.02", ".01"):
            self.assertEqual(classify(row(ev=value)), "UNCONDITIONAL_EV")

    def test_conditional_zero_is_not_unconditional(self):
        self.assertEqual(classify(row(conditional_ev="0")), "CONDITIONAL_ONLY")

    def test_reason_classes(self):
        cases = {"Original spread eligibility not met": "ORIGINAL_ELIGIBILITY_EXCLUDED",
                 "Original ML eligibility not met": "ORIGINAL_ELIGIBILITY_EXCLUDED",
                 "Original PFPA Under eligibility not met": "ORIGINAL_ELIGIBILITY_EXCLUDED",
                 "Missing slope or line": "MISSING_INPUT",
                 "Missing paired ML or total quote": "MISSING_INPUT",
                 "Unsupported period": "UNSUPPORTED_CONTRACT",
                 WITHHELD: "WITHHELD_AUTHORITY", "unknown": "UNCLASSIFIED"}
        for reason, expected in cases.items():
            with self.subTest(reason=reason):
                self.assertEqual(classify(row(status=reason)), expected)

    def test_reject_mixed_semantics(self):
        with self.assertRaises(ValueError):
            classify(row(ev=0, conditional_ev=0))

    def test_reject_invalid_values(self):
        for value in ("nan", "inf", True, "unavailable"):
            with self.assertRaises(ValueError):
                classify(row(ev=value))

    def test_reject_production(self):
        with self.assertRaises(ValueError):
            classify(row(production="YES"))

    def test_aggregate_keeps_every_record(self):
        rows = [row(ev="0"), row(conditional_ev="-.1"),
                row(status=WITHHELD, market="Moneyline", model_version="ML")]
        before = [dict(r) for r in rows]
        result = audit(rows)
        self.assertEqual(result["records"], 3)
        self.assertEqual(sum(result["states"].values()), 3)
        self.assertEqual(result["by_model"]["ML"], {"WITHHELD_AUTHORITY": 1})
        self.assertEqual(result["by_market"]["Spread"],
                         {"UNCONDITIONAL_EV": 1, "CONDITIONAL_ONLY": 1})
        self.assertFalse(result["production_authorized"])
        self.assertEqual(rows, before)
