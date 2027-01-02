import csv
import unittest
from datetime import datetime as dt
from decimal import Decimal as D
from statistics import mean

from momentum_editions import (HERE, benchmark, bounds, checked, classify, index,
                               late_display, pair, verify_pregame)


class TestEditions(unittest.TestCase):
    def test_projection_fields(self):
        p = dict(home_win_prob=D(".6"), pure_home_win_prob=D(".6"), model_total=6,
                 pure_model_total=6, market_home_prob=None, market_total=None)
        self.assertEqual(classify(p), "NO_FIELDS")
        p["home_win_prob"] = D(".62")
        with self.assertRaises(ValueError):
            classify(p)
        p["market_home_prob"] = D(".620000000000001")
        with self.assertRaises(ValueError):
            classify(p)
        p["market_total"] = 6
        self.assertEqual(classify(p), "MATCH")
        p["market_home_prob"] = D(".55")
        self.assertEqual(classify(p), "DIFFERENT")

    def test_ties_and_orientation(self):
        self.assertAlmostEqual(float(benchmark(D(3), D(3))), .5)
        a, b = benchmark(D(4), D(2)), benchmark(D(2), D(4))
        self.assertGreater(a, b)
        self.assertAlmostEqual(float(a+b), 1.)
        with self.assertRaises(ValueError):
            benchmark(D(-1), D(3))

    def test_hash_and_uniqueness(self):
        with self.assertRaises(ValueError):
            checked(b"changed", "0"*64)
        with self.assertRaises(ValueError):
            index(["same", "same"], str)

    def test_late_decimal_serialization(self):
        card = ("UTA", "71.7", "VAN", "28.3")
        self.assertEqual(late_display(card, D(".28300000000000003")), D(".283"))
        with self.assertRaises(AssertionError):
            late_display(card, D(".284"))

    def test_cutoff_equality(self):
        start = "2026-12-19T17:00:00Z"
        times = (dt.fromisoformat("2026-12-19T16:00:00Z"), dt.fromisoformat(start))
        with self.assertRaises(AssertionError):
            verify_pregame({}, {"projection": {}}, {"start_utc": start}, (), times)

    def test_early_and_revised(self):
        with (HERE/"momentum_editions.csv").open() as f:
            rows = list(csv.DictReader(f))
        first = index([r for r in rows if r["role"] == "PREGAME"], lambda r: r["game_id"])
        revisions = [r for r in rows if r["role"] == "REVISION_ONLY"]
        self.assertEqual((len(first), len(revisions), len(rows)), (41, 5, 46))
        self.assertTrue(all(not r["puckcast_home"] and r["game_id"] in first for r in revisions))
        self.assertEqual(sum(r["pure_home"] == first[r["game_id"]]["pure_home"] for r in revisions), 4)
        self.assertTrue(all(dt.fromisoformat(r["received"]) < dt.fromisoformat(r["start_utc"])
                            for r in first.values()))
        self.assertLess(max(float(r["poisson_gap"]) for r in first.values()), 2e-13)
        original = {k: D(r["puckcast_home"]) for k, r in first.items()}
        pair(first)
        self.assertEqual(original, {k: r["puckcast_home"] for k, r in first.items()})
        day = [r for r in first.values() if r["market_home_status"] != "NO_FIELDS"]
        self.assertEqual(len(day), 7)
        self.assertTrue(all(r["day"] == "2026-12-28" and r["total_midpoint_match"] == "1" for r in day))
        self.assertEqual(sum(r["market_home_status"] == "MATCH" for r in day), 6)
        self.assertAlmostEqual(mean(abs(float(r["home_shift_pp"])) for r in day), 4.6238826, places=6)

    def test_rounding_loss(self):
        self.assertEqual(bounds(D(".5"), D(".5")), (0, 0))
        a, b = bounds(D(".2504"), D(".25"))
        self.assertEqual(a, D(".75")**2-D(".7496")**2)
        self.assertEqual(b, D("1.0016").ln())
