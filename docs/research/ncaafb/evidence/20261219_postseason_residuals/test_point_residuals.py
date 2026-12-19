import tempfile,unittest
from pathlib import Path
import numpy as np
from point_residuals import point_metrics,audit
class ResidualTests(unittest.TestCase):
    def test_hand_calculated(self):
        r=point_metrics([0,2],[2,0],[1,2])
        self.assertEqual((r['baseline_mae'],r['candidate_mae'],r['mae_gain']),(2,.5,1.5))
        self.assertEqual((r['baseline_bias'],r['candidate_bias']),(0,.5))
        self.assertEqual((r['games_improved'],r['games_worsened']),(2,0))
    def test_equal_predictions(self):
        r=point_metrics([1,2],[0,3],[0,3])
        self.assertEqual(r['mae_gain'],0)
        self.assertEqual(r['games_tied'],2)
    def test_invalid(self):
        for a,b,c in [([],[],[]),([0],[1,2],[1]),([0],[1],[float('nan')])]:
            with self.assertRaises(ValueError):point_metrics(a,b,c)
    def test_cohort_and_point_reference(self):
        r=audit(Path("recovered"),Path("site_result.json"))
        n=r["groups"]["NEUTRAL"];h=r["groups"]["NON_NEUTRAL"]
        self.assertEqual((n["margin"]["n"],h["margin"]["n"]),(108,11))
        for m,ref in [("margin",13.186829436355458),("total",14.0692712794876)]:
            candidate=(108*n[m]["candidate_mae"]+11*h[m]["candidate_mae"])/119
            self.assertAlmostEqual(candidate,ref,places=11)
    def test_changed_original(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"holdout.csv").write_text("changed")
            with self.assertRaises(ValueError):audit(p,Path("site_result.json"))
if __name__=="__main__":unittest.main()
