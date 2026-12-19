import tempfile,unittest
from pathlib import Path
import numpy as np
from neutral_discrimination import comparison,summarize,audit
class RankTests(unittest.TestCase):
    def test_rank_references(self):
        self.assertEqual(float(comparison([.2,.8],[0,1]).mean()),1)
        self.assertEqual(float(comparison([.8,.2],[0,1]).mean()),0)
        self.assertEqual(float(comparison([.5,.5],[0,1]).mean()),.5)
    def test_monotonic_order(self):
        a=[-2.,.1,.7,3.];y=[0,1,0,1]
        np.testing.assert_array_equal(comparison(a,y),comparison(np.exp(a),y))
    def test_invalid_and_single_class(self):
        self.assertIsNone(comparison([.1,.3],[1,1]))
        with self.assertRaises(ValueError):comparison([float("nan")],[1])
    def test_paired_identical(self):
        rows=[dict(p=p,srs=p,win=w,year=2023) for p,w in [(.2,0),(.8,1),(.4,1),(.6,0)]]
        r=summarize(rows)
        self.assertEqual(r["paired_gain_interval"],[0.,0.])
        self.assertEqual(r["gain"],0.)
    def test_source_cohort(self):
        r=audit(Path("recovered"),Path("site_result.json"))
        self.assertEqual((r["groups"]["pooled"]["n"],r["groups"]["pooled"]["wins"]),(108,43))
        self.assertEqual(r["groups"]["pooled"]["pairs"],2795)
    def test_changed_input(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"holdout.csv").write_text("changed")
            with self.assertRaises(ValueError):audit(p,Path("site_result.json"))
if __name__=="__main__":unittest.main()
