"""Checks for the original NHL workbook's market-source exceptions."""
import csv
import unittest
from decimal import Decimal

from workbook_market_origins import ROOT, market_values, origin


class WorkbookOriginsTest(unittest.TestCase):
    def test_copied_puck_line_prices_require_both_references(self):
        formulas = {"Q2619": ("IF(R2619>=-110,1.5,-1.5)", "1061", "Q2619:Q2629"),
                    "Q2628": (None, "1061", None), "O2628": ("S2628", None, None),
                    "P2628": ("R2628", None, None)}
        cells = dict(O="-163", P="137", Q="1.5", R="137", S="-163")
        self.assertEqual(origin(2628, "pl", cells, formulas), "line_and_prices_from_ml")
        cells["P"] = "138"
        with self.assertRaises(AssertionError):
            origin(2628, "pl", cells, formulas)

    def test_reversed_prices_and_handicap(self):
        result = market_values("pl", dict(O="-130", P="110", Q="1.5"), True)
        self.assertEqual(result, dict(pl_away=Decimal("-1.5"), pl_price_away="110", pl_price_home="-130"))

    def test_replay_exceptions(self):
        with (ROOT / "workbook_market_origins.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 30)
        self.assertEqual(len({r["game_id"] for r in rows if r["identity"] != "exact"}), 7)
        derived = [r for r in rows if r["origin"].startswith("line_")]
        self.assertEqual({int(r["workbook_row"]) for r in derived}, set(range(2619, 2630)))
        self.assertTrue(all(r["market"] == "pl" for r in derived))
        self.assertEqual([r["game_id"] for r in derived if r["origin"] == "line_and_prices_from_ml"],
                         ["2024020055"])


if __name__ == "__main__":
    unittest.main()
