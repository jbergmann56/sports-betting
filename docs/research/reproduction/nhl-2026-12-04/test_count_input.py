from collections import Counter
from unittest import TestCase

import numpy as np

import count_input as c


class CountInputs(TestCase):
    @classmethod
    def setUpClass(cls):
        c.pin((c.HERE/"../../decisions/2026-12-29-nhl-count-input-protocol.md").read_bytes().replace(
            b"\r\n",b"\n"),c.PROTOCOL)
        cls.rows = c.saved("count_input_inputs.csv",
            "4821cc11c9ab2fd7af0321c069844cd82cded49b3d0b60756fd24e3669c456a6")
        cls.par = c.saved("count_input_parameters.csv",
            "256eb4a340bf489367d36768ed1345b3480f7abe034cc3d0a6164212468b779b")
        cls.stats = c.saved("count_input_sensitivity.csv",
            "3f0d71b23c39f1a3a06584cbf89084f32c84f5ae154eebd8820947c2ab36c8eb")

    def test_rounded_compatibility(self):
        x = dict(day0_over_price="100.00",day0_under_price="-110.00",
                 day0_fair_over_p="0.488372",day0_overround="1.023810")
        low,high,*_ = c.bounds(x)
        self.assertTrue(low<=.5<=high)
        x["day0_under_price"]="-120"
        low,high,*_ = c.bounds(x)
        self.assertGreater(low,high)
        x["day0_under_price"]="-1"
        with self.assertRaises(AssertionError):
            c.bounds(x)

    def test_population(self):
        self.assertEqual(len(self.rows),len({x["game_id"] for x in self.rows}))
        self.assertEqual(Counter((x["input_type"],x["weight"],x["confidence"]) for x in self.rows),
            {("hybrid","0.800","0.800"):48,("hybrid","0.800","0.790"):5,("mixed","1.000","1.000"):1})
        self.assertEqual(sum(abs(float(x["p_rounding_delta"]))>5e-7 for x in self.rows),51)
        self.assertTrue(all(x["jointly_compatible"]=="1" for x in self.rows))
        self.assertEqual({x["game_id"] for x in self.rows if x["confidence"]=="0.790"},
                         {x["game_id"] for x in self.rows if x["under_origin"]=="archive_only"})

    def test_weighted_gradient(self):
        z = np.array([[-1.,1.],[0.,1.],[1.,1.]])
        y,w = np.array([4.,6.,7.]),np.array([1.,.8,.5])
        b = c.weighted(z,y,w)
        self.assertLess(c.check_gradient(z,y,w,b),1e-6)
        np.testing.assert_allclose(b,c.weighted(z,y,2*w),rtol=0,atol=1e-12)
        with self.assertRaises(AssertionError):
            c.check_gradient(z,y,np.ones(3),b)

    def test_medians_are_fit_specific(self):
        x = np.array([[np.nan,2.],[4.,np.nan]])
        stats = np.array([[2.,3.,4.,2.],[1.,0.,1.,1.]])
        np.testing.assert_allclose(c.design(x,stats),[[-.5,2.,1.],[.5,1.,1.]])
        for k in ("median","center","scale"):
            self.assertEqual([x[k] for x in self.par if x["version"]=="ORIGINAL"],
                             [x[k] for x in self.par if x["version"]=="WEIGHT"])

    def test_full_and_common(self):
        self.assertEqual(len(self.stats),10)
        ref = {x["term"]:float(x["coefficient"]) for x in self.par if x["version"]=="ORIGINAL"}
        sizes = dict(ORIGINAL=5599,WEIGHT=5599,HYBRID=5546,MIXED=5598,BOTH=5545)
        for r in self.stats:
            key = r["version"]
            self.assertEqual(int(r["training"]),sizes[key])
            self.assertEqual(int(r["games"]),5599 if r["scope"]=="full" else 5545)
            self.assertLess(float(r["max_gradient"]),1e-6)
            self.assertLessEqual(abs(float(r["signed"])),float(r["mean_absolute"]))
            self.assertLessEqual(float(r["mean_absolute"]),float(r["maximum_absolute"]))
            coefs = [abs(float(x["coefficient"])-ref[x["term"]]) for x in self.par if x["version"]==key]
            self.assertEqual(len(coefs),13)
            self.assertAlmostEqual(max(coefs),float(r["max_abs_parameter_change"]),11)
            self.assertEqual(max(coefs)==0,key=="ORIGINAL")
