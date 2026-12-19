"""Offline Phase 7 regression and authority checks."""
import json
from pathlib import Path
import unittest

try:
    import scipy
    import numpy as np
    import pandas as pd
except ImportError:
    pd = None


class Evidence(unittest.TestCase):
    def test_accounting(self):
        d = json.loads((Path(__file__).resolve().parents[1]/"docs/research/nfl/2026-12-18-phase7.json").read_text())
        self.assertEqual(sum(d["missing_adjustments"].values()), 5136)
        self.assertFalse(d["production_authority"])
        self.assertFalse(d["joint_supported"])
        self.assertIsNone(d["adjusted_kelly"])
        self.assertGreater(d["legacy"]["reversed"]-d["legacy"]["aligned"], .04)
        self.assertAlmostEqual(d["legacy"]["duplicate_reported"]*2, d["legacy"]["internal"])
        hist = d["historical"]
        early, late = [hist["windows"][year] for year in ("2021","2022")]
        self.assertEqual((early["weeks"],early["available"],early["active"],early["unique_games"],
                          early["refunds"]), (55,430,136,126,4))
        self.assertEqual(early["methods"]["one_per_game"]["active"], 126)
        self.assertEqual(late["methods"]["downside"]["active"], 0)
        self.assertEqual(sum(v["inside"] for v in hist["prior_shocks"].values()), 4)
        for window in [early, late]:
            for x in window["mean_weekly_log_delta_vs_quarter"].values():
                self.assertLess(x["interval"][0], 0)
                self.assertGreater(x["interval"][1], 0)


@unittest.skipIf(pd is None, "scientific dependencies unavailable")
class Methods(unittest.TestCase):
    def setUp(self):
        from scripts.research import nfl_phase7
        self.m = nfl_phase7

    def test_source_integrity(self):
        with self.assertRaisesRegex(ValueError, "optimizer hash"):
            self.m.reproduce(b"wrong bytes")

    def test_physical_correlation_and_open_positions(self):
        cases = self.m.synthetic()
        single = cases["single"]["total"]
        self.assertAlmostEqual(single, (.55-.40*1.1)/.95, delta=2e-6)
        self.assertAlmostEqual(cases["open"]["total"], single-.04, delta=2e-6)
        self.assertAlmostEqual(cases["same"]["total"], single, delta=2e-6)
        self.assertGreater(cases["independent"]["total"], single)
        self.assertLess(cases["independent"]["total"], 2*single)
        self.assertAlmostEqual(cases["mixture"]["total"], .16, delta=2e-6)

    def test_drawdown_includes_initial_balance(self):
        d = self.m.metrics([-.5, 1., 0.], np.array([[0,0,0],[1,1,1]]))
        self.assertEqual(d["terminal"], 1.)
        self.assertEqual(d["max_drawdown"], .5)
        self.assertEqual(d["resampled_loss_rate"], .5)
        self.assertEqual(d["loss_weeks"], 1)
        with self.assertRaises(ValueError):
            self.m.metrics([-1.], np.array([[0]]))

    def test_prior_uncertainty_needs_week_clusters(self):
        d = pd.DataFrame(dict(season=[2021]*8, week=list(range(8,16)), y=[0.]*8, p=[.25]*8))
        self.assertEqual(self.m.stress(d)["interval"], [-.25,-.25])
        d.loc[0,"y"] = np.nan
        with self.assertRaisesRegex(ValueError, "insufficient weeks"):
            self.m.stress(d)
