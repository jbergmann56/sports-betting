import unittest
from decimal import Decimal,localcontext
from n26_fixed_rule_audit import ml_rule,finite,literal_gates
class FixedRuleTests(unittest.TestCase):
 def test_zero_gate_anchor_at_ten(self):self.assertEqual(ml_rule(100,-100,10),Decimal('.5'))
 def test_uplift_is_log_odds(self):
  with localcontext() as c:
   c.prec=50;expected=Decimal('.1').exp()/(1+Decimal('.1').exp());self.assertLess(abs(ml_rule(100,-100,9)-expected),Decimal("1e-45"));self.assertNotEqual(ml_rule(100,-100,9),Decimal('.6'))
 def test_missing_nonfinite_rejected(self):
  for x in ['',None,'NaN','Infinity']:
   with self.assertRaises(ValueError):finite(x)
 def test_invalid_price_rejected(self):
  with self.assertRaises(ValueError):ml_rule(0,-110,5)
 def test_gate_parse_literal_only(self):
  self.assertEqual(literal_gates("srs={'x':(1.5,'url')}"),{'x':(1.5,'url')})
  with self.assertRaises(ValueError):literal_gates("srs=__import__('os').system('false')")
 def test_duplicate_gate_assignment_rejected(self):
  with self.assertRaises(ValueError):literal_gates('srs={}\nsrs={}')
if __name__=='__main__':unittest.main()
