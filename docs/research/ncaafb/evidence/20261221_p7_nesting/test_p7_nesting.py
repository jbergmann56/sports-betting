import csv,copy,shutil,tempfile,unittest
from pathlib import Path
from p7_nesting import audit,slack,summarize
class NestingTests(unittest.TestCase):
 def test_enumerated_margin_oracle(self):
  mass={-10:.1,-3:.15,-1:.1,0:.05,1:.1,3:.2,10:.3}
  def triplet(h):return [sum(p for m,p in mass.items() if m+h>0),sum(p for m,p in mass.items() if m+h==0),sum(p for m,p in mass.items() if m+h<0)]
  for h in [-7,-1,0,1,7]:
   expected=sum(p for m,p in mass.items() if (0<m<-h if h<0 else -h<m<0)) if h else 0
   self.assertAlmostEqual(slack(triplet(0),triplet(h),h),expected)
 def test_favorite_push_must_be_in_ml_win(self):
  self.assertLess(slack([.5,0,.5],[.45,.10,.45],-3),0)
 def test_underdog_contains_ml_push(self):
  self.assertLess(slack([.5,.1,.4],[.55,0,.45],3),0)
 def test_zero_line_requires_equal_vector(self):
  self.assertEqual(slack([.5,.1,.4],[.5,.1,.4],0),0);self.assertLess(slack([.5,.1,.4],[.51,.09,.4],0),0)
 def test_original_and_tolerance(self):
  r=audit();self.assertEqual(r['event_ids'],34);self.assertEqual(r['line_sign_counts'],{'negative':12,'positive':22})
  for s in r['states'].values():self.assertEqual(s['violating_games'],0)
 def test_missing_duplicate_identity_rejected(self):
  with open('new_sources/phase7/forward.csv',encoding='utf-8-sig') as f:rs=[r for r in csv.DictReader(f) if r['event_id']=='34654008' and r['market'] in ['Moneyline','Spread'] and r['side']=='Away']
  for x in [rs[:1],rs+[rs[0]]]:
   with self.assertRaises(ValueError):summarize(x)
  x=copy.deepcopy(rs);x[0]['candidate_score_utc']='wrong'
  with self.assertRaisesRegex(ValueError,'identity/clock'):summarize(x)
 def test_source_corruption(self):
  for name in ['lock.json','forward.csv']:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'source';shutil.copytree('new_sources/phase7',p)
    with (p/name).open('a') as f:f.write('changed')
    with self.assertRaises(ValueError):audit(p)
if __name__=='__main__':unittest.main()
