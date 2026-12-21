"""Boundary and offline tests for the frozen release coverage audit."""
import hashlib
import json
import os
from pathlib import Path
import unittest

from scripts.research.nfl_phase6_overlap import champion_gate, reason, review, LAST_RUN


class OverlapChecks(unittest.TestCase):
    def test_price_boundary(self):
        for price, rev2, w8 in [(249, False, False), (250, True, False),
                               (399, True, False), (400, False, True)]:
            row = dict(odds=price, gap=-6, rel=1)
            self.assertEqual(champion_gate("Moneyline", row), rev2)
            self.assertEqual(reason("Moneyline", row) == "eligible", w8)
        self.assertFalse(champion_gate("Moneyline", dict(odds=300, gap=-5)))

    def test_spread_intersection(self):
        row = dict(gap=5, rel=1, line=2.5)
        self.assertTrue(champion_gate("Spread", row))
        self.assertEqual(reason("Spread", row), "eligible")
        for line in (-2.5, 0):
            self.assertEqual(reason("Spread", dict(row, line=line)), "not_underdog")
        self.assertEqual(reason("Spread", dict(row, rel=0)), "nonpositive_slope")
        self.assertFalse(champion_gate("Spread", dict(row, gap=7)))
        with self.assertRaises(ValueError):
            reason("Spread", dict(row, rel=float("nan")))

    def test_total(self):
        row = dict(gap=4, selection="Under")
        self.assertTrue(champion_gate("Total", row))
        self.assertFalse(champion_gate("Total", dict(row, gap=12)))
        self.assertEqual(reason("Total", row), "no_selected_rule")

    def test_sealed_population(self):
        data = Path(os.environ.get("GAMBLING_DATA_DIR", "data"))
        if not (data/"daily/NFL/2026-W15"/LAST_RUN/"betsheet.csv").is_file():
            self.skipTest("private ledger and captures required")
        result = review(data)
        encoded = json.dumps(result, indent=2, sort_keys=True).encode("utf8")
        self.assertEqual(hashlib.sha256(encoded).hexdigest(),
                         "ec08eb5f7cfaf81f63f737b5f70ae6a2a03e2d2ab346fd8549e4e81535c15e41")
        self.assertEqual(result["coverage"]["game_market_runs"], 942)
        self.assertEqual(result["coverage"]["same_contract"], 0)
        self.assertEqual(result["champion_sides"], {
            "Spread/not_underdog": 24, "Total/no_selected_rule": 31, "Moneyline/below_plus_400": 9})
        self.assertEqual(result["once_per_capture"], {
            "Spread/not_underdog": 23, "Total/no_selected_rule": 29, "Moneyline/below_plus_400": 9})
        self.assertEqual(result["prospective_admitted"], 0)
        self.assertFalse(result["authority_change"])
