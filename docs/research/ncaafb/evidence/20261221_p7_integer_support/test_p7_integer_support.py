import csv,copy,unittest
from pathlib import Path
from unittest.mock import patch
from p7_integer_support import audit,valid_score,integer_identity,summarize
def fixture():
 rs=[]
 for market,side,line,v in [('Moneyline','Away','',[.5,0,.5]),('Spread','Away','2.5',[.6,0,.4]),('Total','Over','51.5',[.4,0,.6])]:
  r=dict(event_id='one',matchup='Synthetic',market=market,side=side,line=line)
  for state in ['raw','cal']:
   r.update({state+'_p_'+k:str(x) for k,x in zip(['win','push','loss'],v)})
  rs.append(r)
 return rs
SUPPORT=[[2020,8,'x',0,50,3,51],[2020,8,'y',0,50,-7,49]]
class IntegerSupportTests(unittest.TestCase):
 def test_score_parity_nonnegative_no_tie(self):
  self.assertTrue(valid_score(7,41))
  for m,t in [(0,40),(8,41),(7.5,42),(50,41),(1,-1),(float('nan'),41)]:self.assertFalse(valid_score(m,t))
 def test_integer_boundary_enumeration(self):
  mass={-2:.2,-1:.1,0:.05,1:.15,2:.5}
  def triplet(h):return [sum(p for m,p in mass.items() if m+h>0),sum(p for m,p in mass.items() if m+h==0),sum(p for m,p in mass.items() if m+h<0)]
  for h in [-1,-.5,0,.5,1]:self.assertAlmostEqual(integer_identity(triplet(0),triplet(h),h),0)
 def test_half_point_push_is_reported(self):
  r=fixture();r[1]['raw_p_push']='.01';r[1]['raw_p_loss']='.39';out=summarize(SUPPORT,r)
  self.assertEqual(out['markets']['Spread']['states']['raw']['zero_push_violations'],1)
 def test_absent_integer_support_push_is_reported(self):
  r=fixture();r[2]['line']='52';r[2]['cal_p_push']='.02';r[2]['cal_p_loss']='.58';out=summarize(SUPPORT,r)
  self.assertEqual(out['markets']['Total']['states']['cal']['zero_push_violations'],1)
 def test_missing_duplicate_or_invalid_support_rejected(self):
  for rs in [fixture()[:2],fixture()+[fixture()[0]]]:
   with self.assertRaises(ValueError):summarize(SUPPORT,rs)
  with self.assertRaisesRegex(ValueError,'integer score'):summarize([[2020,8,'x',0,50,7,40]],fixture())
 def test_original_support_and_coverage(self):
  r=audit();self.assertEqual((r['support_games'],r['event_ids'],r['canonical_contracts']),(2851,34,102));self.assertEqual(r['boundary_identity_violations'],0)
  for m in r['markets'].values():
   for s in m['states'].values():self.assertEqual(s['zero_push_violations'],0)
 def test_model_and_forward_corruption_rejected(self):
  original=Path.read_bytes
  for name in ['dependencies/p6verified_model.json','new_sources/phase7/forward.csv']:
   def changed(p):return original(p)+(b'changed' if str(p)==name else b'')
   with patch.object(Path,'read_bytes',changed):
    with self.assertRaises(ValueError):audit()
if __name__=='__main__':unittest.main()
