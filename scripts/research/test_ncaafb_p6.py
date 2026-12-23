"""Run with NCAAFB_DATA pointing to the private data directory for archive parity."""
import json
import os
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from scripts.research.ncaafb_p6 import Model, freeze, inputs, priced, read, sha
from scripts.research.ncaafb_p6_report import (check_pairs, december_check, eligible, forecasts,
                                                load_run, now, publish, verify)


class Contracts(unittest.TestCase):
    def setUp(self):
        self.m = Model.__new__(Model)
        self.m.margin = np.array([7, -3, 14])
        self.m.total = np.array([51, 47, 58])
        self.w = np.array([.3, .2, .5])

    def test_whole_and_refund(self):
        p = self.m.probability(self.w, "Spread", "Away", -7)
        self.assertEqual(p, (.5, .3, .2))
        self.assertEqual(self.m.probability(self.w, "Total", "Under", 51), (.2, .3, .5))
        result = priced(p, 100, "test")
        self.assertAlmostEqual(result.ev, .3)
        self.assertAlmostEqual(result.full_kelly, .3 / .7)

    def test_half_and_overtime(self):
        self.assertEqual(self.m.probability(self.w, "Moneyline", "Home", None), (.2, 0, .8))
        self.assertEqual(self.m.probability(self.w, "Spread", "Home", 7.5), (.5, 0, .5))
        self.assertEqual(self.m.probability(self.w, "Total", "Over", 50.5), (.8, 0, .2))

    def test_no_fallback(self):
        for line in (None, 7.25, -6, float("nan")):
            with self.assertRaises(ValueError):
                self.m.probability(self.w, "Spread", "Away", line)
        with self.assertRaises(ValueError):
            inputs({}, "a", "b", True)
        with self.assertRaises(ValueError):
            priced((.4, 0, .6), -99, "q")
        with self.assertRaises(ValueError):
            Model(b"tamper")

    def test_receipt(self):
        self.assertEqual(eligible(dict(quote_status="SUSPENDED")), "SUSPENDED")
        q = dict(quote_status="OFFERED_PREGAME", live="1")
        self.assertEqual(eligible(q), "Not pregame")
        q.update(live="0", physical_game="1", snapshot_as_of_utc="2026-12-01T00:00Z",
                 received_utc="2026-12-02T00:00Z", start_utc="2026-12-02T00:00Z")
        self.assertEqual(eligible(q), "Not pregame")
        with self.assertRaises(ValueError):
            verify(dict(period="First Half"), q)


@unittest.skipUnless(os.getenv("NCAAFB_DATA"), "Private ESPN and Bovada archives required")
class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = Path(os.environ["NCAAFB_DATA"])
        cls.history = data / "daily/NCAAFB/research_20261218/validation"
        cls.parent_run = data / "daily/NCAAFB/2026-12-19/20261220T034301Z_f480a9cb"
        cls.captures = data / "captures"
        cls.model = Model(freeze(cls.history))
        cls.loaded = load_run(cls.parent_run, cls.captures)
        cls.rows = list(forecasts(cls.model, cls.loaded, now()))

    def test_real_prices(self):
        check_pairs(self.rows)
        self.assertEqual(len(self.rows), 210)
        self.assertEqual(Counter(x["market"] for x in self.rows if "ev" in x),
                         {"Spread": 68, "Moneyline": 68, "Total": 68})
        self.assertEqual(sum(r["reason"] == "SUSPENDED" for r in self.rows), 6)
        for r in self.rows:
            self.assertEqual(r["production"], "NO")
            if r["status"] == "BLOCKED":
                self.assertNotIn("p_win", r)
                continue
            self.assertAlmostEqual(r["p_win"] + r["p_push"] + r["p_loss"], 1)
            self.assertEqual(r["adjusted_kelly"], 0)
            if r["line"] and float(r["line"]).is_integer():
                self.assertGreater(r["p_push"], 0)
            else:
                self.assertEqual(r["p_push"], 0)
        spread = next(r for r in self.rows if r["quote_id"] == "42567774731")
        self.assertAlmostEqual(spread["p_win"], .2914949858104725)
        self.assertAlmostEqual(spread["p_push"], .05319668306805728)
        self.assertAlmostEqual(spread["ev"], -.39504495093354836)

    def test_historical_reversal(self):
        rows = list(december_check(self.model, self.loaded, self.captures))
        self.assertEqual(len(rows), 48)
        buffalo = next(r for r in rows if r["event_id"] == "34652211" and r["market"] == "Spread"
                       and r["side"] == "Away")
        self.assertEqual((buffalo["actual_margin"], buffalo["outcome"]), (9, "LOSS"))

    def test_append_only(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "new"
            before = sha(self.parent_run / "all.csv")
            info = publish(self.history, self.captures, self.parent_run, out)
            self.assertEqual(info["original_records"], 350)
            self.assertEqual(info["validation"]["bowls_Total"]["n"], 119)
            self.assertEqual(info["validation"]["regular_Spread"]["n"], 1187)
            self.assertEqual(len(read(out / "positive_research.csv")), 87)
            self.assertEqual(len(read(out / "comparison.csv")), 210)
            self.assertEqual(sha(self.parent_run / "all.csv"), before)
            self.assertEqual(json.loads((out / "receipt.json").read_bytes())["production"], "NO")
            with self.assertRaises(FileExistsError):
                publish(self.history, self.captures, self.parent_run, out)

    def test_stale_and_late(self):
        from copy import deepcopy
        loaded = deepcopy(self.loaded)
        first = loaded[1][0]
        loaded[6][first["espn_id"]]["state"] = "in"
        r = next(forecasts(self.model, loaded, now()))
        self.assertEqual(r["status"], "BLOCKED")
        self.assertNotIn("ev", r)
        self.assertNotIn("full_kelly", r)
        q = loaded[2][first["event_id"], first["market"], first["side"]]
        with self.assertRaises(ValueError):
            verify(first, dict(q, price_id="other"))

    def test_missing_and_symmetry(self):
        with self.assertRaises(ValueError):
            self.model.weights(float("nan"), 52)
        w1, _ = self.model.weights(-6, 48)
        w2, _ = self.model.weights(6, 48)
        a = self.model.probability(w1, "Spread", "Away", 6)
        b = self.model.probability(w2, "Spread", "Home", 6)
        np.testing.assert_allclose(a, b, atol=1e-12)
