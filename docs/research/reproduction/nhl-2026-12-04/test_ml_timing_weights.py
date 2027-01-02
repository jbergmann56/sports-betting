import csv
from pathlib import Path
from statistics import mean
import unittest

import ml_timing_weights as mt


class TimingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Path(__file__).with_name("side_audit.csv").open(encoding="utf8") as f:
            cls.rows = list(csv.DictReader(f))
        for row in cls.rows:
            for k in ("away_brier", "away_log"):
                row[k] = float(row[k])

    def test_subset(self):
        subset = mt.restrict({1: .1, 2: .3, 3: .6}, {2, 3})
        self.assertEqual(set(subset), {2, 3})
        self.assertAlmostEqual(subset[2], 1/3, places=15)
        self.assertAlmostEqual(subset[3], 2/3, places=15)
        for invalid in (set(), {1, 2}):
            with self.assertRaises(ValueError):
                mt.restrict({1: .1}, invalid)

    def test_drift(self):
        with self.assertRaises(ValueError):
            mt.compute(self.rows[:-1])

    def test_dates_and_mass(self):
        ledger, result = mt.compute(self.rows)
        self.assertEqual((len(ledger), len(result)), (13, 6))
        self.assertEqual([r["day"] for r in ledger], ["2026-12-20"]*8 + ["2026-12-21"]*5)
        for key in ("equal_games", "restricted_team", "recalculated_team"):
            self.assertAlmostEqual(sum(r[key] for r in ledger), 1)
        for r in ledger:
            self.assertAlmostEqual(r["restricted_team"], r["full_team"]*29/18)

    def test_team_means(self):
        ledger, result = mt.compute(self.rows)
        teams = {r[k] for r in ledger for k in ("away", "home")}
        self.assertEqual(len(teams), 25)
        for r in result:
            def loss(model):
                sample = [x for x in self.rows if x["model"] == model and x["day"] in mt.KEEP]
                return mean(mean(x[r["metric"]] for x in sample if t in (x["away"], x["home"]))
                            for t in teams)
            self.assertAlmostEqual(loss(r["model"])-loss(mt.mw.sa.hb.DAY), r["recalculated_team"])
            self.assertAlmostEqual(r["full_team"]+r["coverage_shift"]+r["recount_shift"],
                                   r["recalculated_team"])
