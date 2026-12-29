import unittest
from scripts.research.ncaafb_close_weighting import weighting
class CloseWeightTests(unittest.TestCase):
    def test_forecast_and_key_weighting_differ(self):
        r=weighting([("a",.8,1,0),("a",.8,1,0),("b",.2,0,0)],replicates=20)
        self.assertAlmostEqual(r["equal_key_delta"],.3)
        self.assertAlmostEqual(r["equal_forecast_delta"],.4)
        self.assertTrue(r["record_formula_check"])
    def test_no_label_change_has_zero_interval(self):
        r=weighting([("a",.7,1,1),("b",.4,0,0)],replicates=20)
        self.assertEqual(r["equal_forecast_delta"],0)
        self.assertEqual(r["equal_forecast_descriptive_cluster_bootstrap_95"],[0.,0.])

