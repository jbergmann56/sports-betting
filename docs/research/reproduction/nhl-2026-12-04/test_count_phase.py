import unittest
import numpy as np

import count_phase as c


class PhaseTests(unittest.TestCase):
    def test_pure_between(self):
        d = c.split(np.array([.25,.25,.75]),np.array([0,0,1]),np.array(["R","R","P"]),.5)
        self.assertAlmostEqual(d["within"],0)
        self.assertAlmostEqual(d["between_variance"],1/18)
        self.assertAlmostEqual(d["between_covariance"],1/9)
        self.assertAlmostEqual(d["delta"],-.1875)

    def test_pure_within(self):
        d = c.split(np.array([.25,.75]*2),np.array([0,1]*2),np.array(["R","R","P","P"]),.5)
        self.assertEqual(d["between"],0)
        self.assertEqual(d["within"],-.1875)

    def test_single_phase(self):
        d = c.split(np.array([.4,.4]),np.array([0,1]),np.array(["P","P"]),.5)
        self.assertEqual(d["between"],0)
        self.assertAlmostEqual(d["bias_change"],.01)

    def test_unknown_phase(self):
        with self.assertRaises(AssertionError):
            c.split(np.array([.4]),np.array([1]),np.array(["X"]),.5)

    def test_omit(self):
        d = c.limits(-1,[1,-1,0,None])
        self.assertEqual((d["ties"],d["reversals"],d["missing"]),(1,1,1))

    def test_nested(self):
        s = c.summary(np.array([.25,.75]),np.array([0,1]),.4,.5)
        self.assertAlmostEqual(s["phase_vs_all_brier"],.01)
        self.assertAlmostEqual(s["vs_phase_brier"],-.1975)

    def test_replay(self):
        out = c.run()
        self.assertEqual(sum(x["games"] for x in out["scores"]),2798*5)
        self.assertEqual(sum(x["missing"] for x in out["ranges"]),0)
        self.assertEqual(len([r for r in out["components"] if r["omitted"]]),375)
