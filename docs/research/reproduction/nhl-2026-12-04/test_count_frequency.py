import unittest
from math import log

import numpy as np
from scipy.stats import t

import count_frequency as f


class FrequencyTests(unittest.TestCase):
    def test_exact_rate(self):
        prev = [dict(year="2023",game_id=i,total=v,date="2023-06-01") for i,v in enumerate([6,7,10])]
        current = [dict(year="2024",game_id=3,date="2023-10-01")]
        self.assertEqual(f.prior(prev,current)["rate"],2/3)
        for field,bad in (("date","2023-06-01"),("year","2025"),("game_id",1)):
            with self.assertRaises(AssertionError):
                f.prior(prev,[dict(current[0],**{field:bad})])

    def test_decomposition(self):
        s,m = f.comparison(np.array([.25,.75]),np.array([0,1]),.6)
        self.assertAlmostEqual(s["bias_squared_change"],-.01)
        self.assertEqual(s["variance"],.0625)
        self.assertEqual(s["covariance"],.125)
        self.assertAlmostEqual(s["brier_change"],.0625-.26)
        np.testing.assert_allclose(m["log_loss"][0],[-log(.75)]*2)

    def test_bad_probabilities(self):
        for p,y,rate in ((0,0,.4),(.5,2,.4),(.5,1,1),(np.nan,1,.3)):
            with self.assertRaises(AssertionError):
                f.comparison(np.array([p]),np.array([y]),rate)

    def test_week_correction(self):
        d = np.array([1.,1.,-1.,0.])
        drops,r,s = f.blocks(d,np.array(["a","a","b","c"]))
        self.assertEqual(drops["a"],-.5)
        self.assertEqual(r["reversals"],1)
        se = ((1.5**2+1.25**2+.25**2)*1.5)**.5/4
        self.assertAlmostEqual(s["low"],.25-t.ppf(.975,2)*se)
        self.assertAlmostEqual(s["p_raw"],2*t.sf(.25/se,2))

    def test_zero_variance(self):
        _,r,s = f.blocks(np.zeros(3),np.array(["a","b","c"]))
        self.assertEqual(r["ties"],3)
        self.assertNotIn("p_raw",s)

    def test_weighted_phase(self):
        a,b = f.contributions(np.array([.5,.25,-.75]),np.array(["R","R","P"]))
        self.assertEqual(a["contribution"],.25)
        self.assertEqual(b["contribution"],-.25)

    def test_holm_family(self):
        rows = [dict(year="2025",model=str(i//2),metric=i%2,p_raw=v,holm=None)
                for i,v in enumerate([.001,.003,.02,None,.3,.4,.5,.6])]
        rows.extend([dict(rows[0],model="anchor"),dict(rows[0],year="2024")])
        f.adjust(rows)
        self.assertAlmostEqual(rows[0]["holm"],.008)
        self.assertAlmostEqual(rows[1]["holm"],.021)
        self.assertTrue(all(rows[i]["holm"] is None for i in (3,8,9)))
        with self.assertRaises(AssertionError):
            f.adjust(rows[1:])

    def test_pinned_results(self):
        out = f.run()
        self.assertEqual([r["prior_overs"] for r in out["summary"]],[676]*5+[633]*5)
        self.assertEqual(sum(r["holm"] is not None for r in out["scores"]),8)
        self.assertEqual(len(out["weeks"]),750)
