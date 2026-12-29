import unittest
from scripts.research.ncaafb_label_sensitivity import validate_probability,summarize
class SensitivityTests(unittest.TestCase):
    def setUp(self):
        self.row={"prob":".55","ev":".05","side":"Home","Away Line":"3","Team line":"-3"}
        self.source=[{"Home Line Odds":"-110"}]
    def test_selected_probability_identity(self):
        self.assertEqual(validate_probability(self.row,self.source),"supported_scalar")
    def test_wrong_ev_rejected(self):
        self.row["ev"]=".1"
        self.assertEqual(validate_probability(self.row,self.source),"EV_probability_price_conflict")
    def test_ambiguous_price_rejected(self):
        self.source.append({"Home Line Odds":"-105"})
        self.assertEqual(validate_probability(self.row,self.source),"ambiguous_or_missing_price")
    def test_selected_line_rejected(self):
        self.row["Team line"]="3"
        self.assertEqual(validate_probability(self.row,self.source),"selected_line_conflict")
    def test_game_key_equal_weight(self):
        r=summarize([("a",.8,1,0),("a",.8,1,0),("b",.2,0,0)])
        self.assertAlmostEqual(r["game_equal_Brier_old"],.04)
        self.assertAlmostEqual(r["game_equal_Brier_repaired"],.34)
        self.assertEqual(r["game_keys"],2)

