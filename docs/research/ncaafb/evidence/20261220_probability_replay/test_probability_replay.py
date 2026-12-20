import shutil,tempfile,unittest
from pathlib import Path
from probability_replay import *
A=Path('inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip')
class ProbabilityTests(unittest.TestCase):
 def test_original_vectors(self):
  r=audit(A,'originals')
  self.assertEqual((r['ledger_rows'],r['replayed_vectors'],r['untouched_missing_rows'],r['numeric_probability_cells']),(390,69,321,207))
  self.assertLess(r['by_model'][SHADOW]['max_absolute_error'],1e-10)
  self.assertEqual(r['by_model'][OU]['max_absolute_error'],0)
  self.assertEqual((r['physical_games'],r['shadow_whole_line_vectors'],r['shadow_positive_push_vectors']),(34,32,32))
 def test_original_input_corruption(self):
  for name in ['run_receipt.json','features.csv','all.csv']:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'orig';shutil.copytree('originals',p)
    with (p/name).open('a') as f:f.write('changed')
    with self.assertRaisesRegex(ValueError,'hash mismatch'):audit(A,p)
 def test_archive_integrity(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'wrong.zip';p.write_bytes(b'changed')
   with self.assertRaisesRegex(ValueError,'Archive hash'):audit(p,'originals')
 def test_probability_mismatch_and_nonfinite(self):
  s=dict(p_win='.5',p_push='0',p_loss='.5')
  for p in [(.6,0,.4),(float('nan'),0,1),(.5,.1,.5)]:
   with self.assertRaises(ValueError):compare(s,p)
 def test_ou_gate_and_integer_separation(self):
  r=dict(market='Total',side='Under',line='55.5');f=dict(pfpa='50.5')
  for a,b in zip(ou_vector(r,f,54/99),(54/99,0,45/99)):self.assertAlmostEqual(a,b)
  for x,y in [(dict(r,side='Over'),f),(r,dict(pfpa='50.6')),(dict(r,line='56'),f)]:
   with self.assertRaises(ValueError):ou_vector(x,y,54/99)
 def test_roundoff_tolerance(self):
  self.assertLess(compare(dict(p_win='.5',p_push='0',p_loss='.5'),(.5+1e-12,0,.5-1e-12)),1e-10)
if __name__=='__main__':unittest.main()
