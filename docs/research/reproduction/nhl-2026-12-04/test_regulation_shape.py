import unittest
from collections import defaultdict

import numpy as np
from scipy.stats import poisson

import october_rest as rest
import regulation_shape as s
from count_forward import HERE, local, records


class RestChecks(unittest.TestCase):
    def test_opener_fields_distinct(self):
        x = rest.inputs([],"2022-10-02")
        for key in ("back_to_back","days_since_game","gf_last10","win_pct_before"):
            self.assertEqual(x[key],"")
        self.assertEqual((x["rest"],x["b2b"]),(3,0))

    def test_history_before_date(self):
        a = [("2022-10-01","1",1,4)]
        with self.assertRaises(ValueError):
            rest.inputs(a,"2022-10-01")
        b = rest.inputs(a,"2022-10-02")
        self.assertEqual((b["back_to_back"],b["rest"],b["ga_last10"]),(1,1,4))
        c = rest.inputs(a,"2022-10-08")
        self.assertEqual((c["days_since_game"],c["rest"],c["b2b"]),(7,5,0))

    def test_windows(self):
        rows = [("2022-10-%02d"%i,str(i),i,0) for i in range(1,12)]
        r = rest.inputs(rows,"2022-10-12")
        self.assertEqual((r["gf_last5"],r["gf_last10"],r["wins_before"]),(9,6.5,11))

    def test_clock_no_replay(self):
        clocks = records(local(HERE/"october_rest_clocks.csv",
            "2cd681d68ba3e2838bb329299b05bd46c13a7bf44bdc30bfe05055d5a2853a0e"))
        editions = defaultdict(list)
        for r in clocks:
            self.assertEqual((r["replay"],r["issuance"]),("BLOCKED","UNVERIFIED"))
            editions[r["game_id"],r["capture"],r["edition"]].append(r["available_history"])
        self.assertEqual(len(editions),79)
        self.assertEqual([k[2] for k,v in editions.items() if v==["FULL","FULL"]],["selected"]*16)


class RegulationChecks(unittest.TestCase):
    def test_smoothing(self):
        n,h = s.prior([0,4,7,7])
        self.assertEqual(n[7],2)
        self.assertTrue(np.all(h>0))
        self.assertAlmostEqual(h.sum(),1.)
        np.testing.assert_allclose(5*h-n,poisson.pmf(s.N,4.5),atol=1e-14)
        for x in ([],[1,81],[1,-1],[0,0],[2.5]):
            with self.assertRaises(ValueError):
                s.prior(x)

    def test_transfer(self):
        mu = np.array([3.5,6.,7.,12.])
        _,h = s.prior([5,6,7,8,3,0,4])
        b,r,f = s.tilt(h,.33,mu)
        self.assertTrue(np.all(np.diff(b)>0))
        np.testing.assert_allclose(f@np.arange(82),mu,atol=1e-10)
        self.assertTrue(np.all(f[:,0]==0) and np.all(f[:,81]>0))
        np.testing.assert_allclose(f[:,7],r[:,7]+s.t.rule(.33)[6]*r[:,6])
        with self.assertRaises(ValueError):
            s.tilt(h,.33,[np.nan])

    def test_parent_parity(self):
        mu = np.array([3.,6.,8.])
        _,_,f = s.tilt(poisson.pmf(s.N,6.),.42,mu)
        _,_,base = s.t.distribution(mu,.42)
        np.testing.assert_allclose(f[:,:-1],base,atol=1e-12)

    def test_model_labels_and_prices(self):
        old = records(local(HERE/"tie_offset_quotes.csv",s.QUOTE))
        new = records(local(HERE/"regulation_shape_quotes.csv",
            "7f64614764d00c7f56be6d18b739a83b41b41484d1775e5c4adcfa0d8ad05660"))
        self.assertEqual(len(new),163)
        for r,row in zip(old,new,strict=True):
            for k in r:
                if not k.startswith("parent"):
                    self.assertEqual(r[k],row[k])
            self.assertAlmostEqual(float(row["shape"])*(1-float(row["shape_push"])),float(row["shape_over"]))

    def test_family(self):
        tests = records(local(HERE/"regulation_shape_tests.csv",
            "bce1f6ef62259e4e78fc8cd617b7b1c6eb57412f711b79f8c81ee90a636ea4d0"))
        self.assertEqual(len({r["pair"] for r in tests}),7)
        self.assertEqual([int(r["blocks"]) for r in tests],[75]*4+[19]*3)
        self.assertTrue(all(float(r["holm"])>=float(r["p_raw"]) for r in tests))
