import shutil,tempfile,unittest
from pathlib import Path
from feature_probability_sensitivity import *
A=Path('inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip')
class SensitivityTests(unittest.TestCase):
 def test_original_fixed_quote_pairs(self):
  r=audit(A,'originals');self.assertEqual(r['overall']['games'],34)
  self.assertEqual((r['away_win_increases'],r['away_win_decreases']),(16,18))
  self.assertAlmostEqual(r['overall']['max_absolute_away_win_change_pp'],.5728454954136708)
  self.assertEqual(r['missing_probability_rows_preserved'],321)
  self.assertLess(r['max_vector_delta_sum_error'],1e-12)
 def test_no_change_and_reversal(self):
  v=(.4,.1,.5);w=(.42,.09,.49)
  self.assertEqual(changes(v,v),([0.,0.,0.],0.))
  a,t=changes(v,w);b,u=changes(w,v)
  self.assertEqual(a,[-x for x in b]);self.assertEqual(t,u)
 def test_invalid_vectors(self):
  for v in [(float('nan'),0,1),(.5,.5,.5),(-.1,.5,.6),(.5,.5)]:
   with self.assertRaises(ValueError):changes((.4,.1,.5),v)
 def test_duplicate_feature_identity(self):
  with self.assertRaises(ValueError):indexed([{'game_id':'1'},{'game_id':'1'}])
 def test_partition_and_tv(self):
  r=audit(A,'originals');self.assertEqual(sum(v['games'] for v in r['by_line_type'].values()),34)
  for x in r['rows']:
   if x['line_type']=='HALF':self.assertAlmostEqual(abs(x['delta_away_win_pp']),x['total_variation_pp'])
  self.assertEqual(r['by_line_type']['HALF']['max_absolute_push_change_pp'],0.)
 def test_source_corruption(self):
  for name in ['dec15_features.csv','features.csv','all.csv']:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'orig';shutil.copytree('originals',p)
    with (p/name).open('a') as f:f.write('changed')
    with self.assertRaisesRegex(ValueError,'Source hash mismatch'):audit(A,p)
if __name__=='__main__':unittest.main()
