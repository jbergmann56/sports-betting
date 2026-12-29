from math import log
from unittest import TestCase

import numpy as np

import elapsed_phase as e


class ElapsedPhase(TestCase):
    @classmethod
    def setUpClass(cls):
        e.a.local(e.a.HERE/"../../decisions/2026-12-29-nhl-elapsed-phase-protocol.md",e.DESIGN)
        cls.metrics = e.lineage.w.saved("elapsed_phase_metrics.csv",
            "18d28bf8222fccfd8ec8a77fe4026e73f3b4eb4942e9e5b4d5f468b919b109a4")
        cls.rows = e.lineage.w.saved("elapsed_phase_tests.csv",
            "9b9fab4d40ce006661fd131165b0611718a4a4f47b1ee45aa67cc300f5f90629")

    def test_pairing(self):
        r = e.paired(np.array([1,0,0]),np.array([.5,.5,.5]),np.array([.75,.25,.75]),[1,1,2])
        self.assertAlmostEqual(r["delta"],(2*log(2/3)+log(2))/3)
        self.assertAlmostEqual(r["omit_min"],log(2/3))
        self.assertAlmostEqual(r["omit_max"],log(2))
        with self.assertRaises(AssertionError):
            e.paired(np.array([1,0]),np.array([.5,0]),np.array([.5,.5]),[1,2])

    def test_zero_signal(self):
        x = np.array([.4,.6])
        r = e.paired(np.array([1,0]),x,x,[1,2])
        self.assertIsNone(r["p_raw"])
        self.assertEqual(r["delta"],0)

    def test_targets(self):
        self.assertEqual(len(self.metrics),12)
        self.assertEqual(len(self.rows),6)
        for r in self.rows:
            y = r["year"]
            self.assertIn(y,("2024","2025"))
            self.assertEqual((r["games"],r["weeks"]),("1400","38") if y=="2024" else ("1398","37"))
            v = {m["model"]:m for m in self.metrics if (y,r["market"])==(m["year"],m["market"])}
            for k,field in (("log_loss","delta"),("brier","brier_change")):
                self.assertAlmostEqual(float(v["elapsed"][k])-float(v["original"][k]),float(r[field]),10)
            self.assertEqual(v["original"]["observed"],v["elapsed"]["observed"])
            self.assertLessEqual(float(r["mean_absolute_move"]),float(r["max_move"]))

    def test_adjustment(self):
        self.assertTrue(all(r["p_raw"]==r["holm"]=="" for r in self.rows if r["year"]=="2024"))
        primary = sorted((r for r in self.rows if r["year"]=="2025"),key=lambda r:float(r["p_raw"]))
        self.assertEqual(len(primary),3)
        adjusted = 0
        for i,r in enumerate(primary):
            adjusted = max(adjusted,min(1,(3-i)*float(r["p_raw"])))
            self.assertAlmostEqual(float(r["holm"]),adjusted,10)
            self.assertTrue(float(r["low"])<0<float(r["high"]))
