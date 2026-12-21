import copy,shutil,tempfile,unittest
from pathlib import Path
from p7_displacement import audit,summarize
def fixture():
 rs=[]
 for market,a,b in [('Moneyline','Away','Home'),('Spread','Away','Home'),('Total','Over','Under')]:
  for side,raw,cal in [(a,[.4,.1,.5],[.35,.15,.5]),(b,[.5,.1,.4],[.5,.15,.35])]:
   r={'event_id':'fixed','matchup':'Synthetic','market':market,'side':side}
   for prefix,v in [('raw',raw),('cal',cal)]:r.update({prefix+'_p_'+k:str(x) for k,x in zip(['win','push','loss'],v)})
   rs.append(r)
 return rs
class DisplacementTests(unittest.TestCase):
 def test_analytic_mass_transfer(self):
  r=summarize(fixture())
  for m in r['markets'].values():
   self.assertAlmostEqual(m['mean_signed_win_change_pp'],-5);self.assertAlmostEqual(m['mean_total_variation_pp'],5);self.assertAlmostEqual(m['max_abs_push_change_pp'],5)
 def test_unchanged_vector(self):
  rs=fixture()
  for r in rs:
   for k in ['win','push','loss']:r['cal_p_'+k]=r['raw_p_'+k]
  self.assertEqual(summarize(rs)['markets']['Spread']['mean_total_variation_pp'],0)
 def test_duplicate_missing_or_incoherent_rejected(self):
  rs=fixture()
  for altered in [rs+[rs[0]],rs[1:]]:
   with self.assertRaises(ValueError):summarize(altered)
  rs=copy.deepcopy(rs);rs[1]['cal_p_win']='.45';rs[1]['cal_p_loss']='.40'
  with self.assertRaisesRegex(ValueError,'incoherence'):summarize(rs)
 def test_original_and_frozen_receipt(self):
  r=audit();self.assertEqual((r['event_ids'],r['contract_rows']),(34,204));self.assertEqual(r['max_opposite_side_error'],0);self.assertEqual(r['model_fits'],0)
  self.assertEqual(r['markets']['Total']['win_change_above_1pp'],29)
 def test_corruption_rejected(self):
  for name in ['lock.json','forward.csv']:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'source';shutil.copytree('new_sources/phase7',p)
    with (p/name).open('a') as f:f.write('changed')
    with self.assertRaises(ValueError):audit(p)
if __name__=='__main__':unittest.main()
