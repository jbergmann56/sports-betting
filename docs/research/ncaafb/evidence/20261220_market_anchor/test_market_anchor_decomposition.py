import shutil,tempfile,unittest
from pathlib import Path
from market_anchor_decomposition import *
A=Path('inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip')
class AnchorTests(unittest.TestCase):
 def test_original_fixed_population(self):
  r=audit(A,'originals');s=r['overall'];self.assertEqual(s['games'],34)
  self.assertEqual((s['old_current_contribution_sign_reversals'],s['source_change_exceeds_current_contribution'],s['near_zero_current_states']),(2,3,0))
  self.assertAlmostEqual(s['absolute_current_slope_contribution_pp']['mean'],.552956161374124)
  self.assertLess(r['max_decisive_anchor_error'],1e-10)
  self.assertEqual({x['event_id'] for x in r['rows'] if x['sign_reversal']},{'34654007','34655198'})
 def test_price_implied_probability(self):
  self.assertAlmostEqual(implied(-110),110/210);self.assertAlmostEqual(implied(163),100/263)
 def test_near_zero_ratio_states(self):
  self.assertIsNone(ratio(.01,0));self.assertIsNone(ratio(.01,1e-13))
  self.assertEqual(ratio(-.02,.01),2)
 def test_decomposition_and_half_point_push(self):
  r=audit(A,'originals')
  for x in r['rows']:
   self.assertAlmostEqual(x['current_slope_contribution_pp']-x['old_slope_contribution_pp'],x['source_change_pp'])
   if x['line_type']=='HALF':self.assertEqual(x['current_push_contribution_pp'],0)
 def test_corrupted_originals(self):
  for name in ['dec15_features.csv','features.csv','all.csv','run_receipt.json']:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'orig';shutil.copytree('originals',p)
    with (p/name).open('a') as f:f.write('changed')
    with self.assertRaisesRegex(ValueError,'Input hash mismatch'):audit(A,p)
 def test_invalid_summary_population(self):
  for v in [[],[float('nan')],[float('inf')]]:
   with self.assertRaises(ValueError):stats(v)
if __name__=='__main__':unittest.main()
