import shutil,tempfile,unittest
from pathlib import Path
from manual_probability_replay import *
A=Path('inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip');P=Path('later/Sports-Betting')
class ManualReplayTests(unittest.TestCase):
 def test_original_stored_replay(self):
  r=audit(A,P);self.assertEqual((r['manual_rows'],r['replayed_rows'],r['compared_win_push_ev_cells'],r['missing_probability_rows_preserved']),(400,81,243,319))
  self.assertEqual(r['shadow_condition_rows'],{'Listed':70,'If played':10})
  self.assertTrue(all(x['max_probability_error']<1e-10 and x['max_ev_error']<1e-10 for x in r['by_model'].values()))
 def test_expected_value_push_and_odds(self):
  self.assertAlmostEqual(ev(.4,.1,-110),.4*100/110-.5)
  self.assertEqual(ev(.5,0,100),0)
  with self.assertRaises(ValueError):ev(.5,0,0)
 def test_bad_vector_and_changed_stored_probability(self):
  r={'win':.5,'push':0,'ev':0,'odds':100}
  for v in [(float('nan'),0,1),(.6,0,.4),(.5,.2,.5)]:
   with self.assertRaises(ValueError):compare(r,v)
 def test_original_total_gate_and_push_separation(self):
  r={'market':'Total','side':'Under','pfpa':50.5,'line':55.5}
  self.assertAlmostEqual(total_vector(r,54/99)[0],54/99)
  for x in [dict(r,side='Over'),dict(r,pfpa=50.6),dict(r,line=56)]:
   with self.assertRaises(ValueError):total_vector(x,54/99)
 def test_source_corruption_rejected(self):
  for n in SHAS:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    for name in SHAS:shutil.copy(P/name,p/name)
    with (p/n).open('a') as f:f.write('changed')
    with self.assertRaisesRegex(ValueError,'Manual original hash mismatch'):audit(A,p)
if __name__=='__main__':unittest.main()
