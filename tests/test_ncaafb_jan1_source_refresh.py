import unittest
from copy import deepcopy
from scripts.research.ncaafb_jan1_source_refresh import audit,inputs

class Jan1SourceRefreshTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.args=inputs()
 def test_new_source_chain_same_population_and_zero_new_finals(self):
  r=audit(*self.args)
  self.assertTrue(r['source_chain_verified'])
  self.assertEqual((r['source_event_count'],r['participant_matches'],r['start_matches']),(47,34,33))
  self.assertEqual(r['coverage'],{'FINAL':22,'QUARANTINED':1,'PENDING':11})
  self.assertEqual((r['prior_final_scores_unchanged'],r['review_grade_margins_verified']),(22,22))
  self.assertEqual(r['new_final_ids'],[])
  self.assertEqual((r['admissions'],r['probabilities_rescored'],r['fits'],r['bootstrap_replays']),(0,0,0,0))
 def test_each_original_corruption_fails_closed(self):
  for name in self.args[0]:
   with self.subTest(name=name):
    a=deepcopy(self.args);a[0][name]+=b' '
    with self.assertRaisesRegex(ValueError,'original pin'):audit(*a)
 def test_review_binding_clock_and_state_mismatches_rejected(self):
  for action,message in [('receipt','receipt binding'),('clock','clock binding'),('states','review states')]:
   a=deepcopy(self.args)
   if action=='receipt':a[1]['sources'][-1]['receipt']='0'*64
   elif action=='clock':a[1]['sources'][-1]['observed']=a[1]['checked']
   else:a[1]['states']['FINAL']+=1
   with self.assertRaisesRegex(ValueError,message):audit(*a)
 def test_prior_score_conflict_and_duplicate_grade_rejected(self):
  a=deepcopy(self.args);next(r for r in a[5]['dispositions'] if r['state']=='FINAL')['away']+=1
  with self.assertRaisesRegex(ValueError,'prior final score conflict'):audit(*a)
  a=deepcopy(self.args);a[3].append(deepcopy(a[3][0]))
  with self.assertRaisesRegex(ValueError,'duplicate espn_id'):audit(*a)
 def test_market_identity_conflict_and_quarantine_retained(self):
  a=deepcopy(self.args);a[4][0]['away_id']='9999'
  with self.assertRaisesRegex(ValueError,'frozen identity conflict'):audit(*a)
  r=audit(*self.args)
  self.assertEqual(r['quarantined_ids'],['401874411'])
  self.assertEqual(r['review_omitted_ids'],['401874320','401874321','401874342'])
  self.assertTrue(all(d['state']=='PENDING' for d in r['dispositions'] if d['espn_id'] in r['review_omitted_ids']))
if __name__=='__main__':unittest.main()
