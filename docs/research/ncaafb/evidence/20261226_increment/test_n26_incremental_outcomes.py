import copy,unittest
from n26_incremental_outcomes import admit,outcome,summarize

def fixture():
 r={'espn_id':'1','matchup':'A @ H','start_utc':'2026-12-24T19:30:00+00:00','away_id':'a','home_id':'h'}
 e={'date':'2026-12-24T19:30Z','status':{'type':{'completed':True,'state':'post','name':'STATUS_FINAL'}},'competitions':[{'competitors':[{'homeAway':'away','team':{'id':'a'},'score':'34'},{'homeAway':'home','team':{'id':'h'},'score':'26'}]}]}
 return r,e
class IncrementalTests(unittest.TestCase):
 def test_final_identity_passes(self):
  r,e=fixture();self.assertEqual(admit(r,e,'2026-12-26T06:31:40Z','2026-12-20T04:48:29Z')['away'],34)
 def test_changed_start_rejected(self):
  r,e=fixture();e['date']='2026-12-24T19:40Z'
  with self.assertRaisesRegex(ValueError,'changed start'):admit(r,e,'2026-12-26T06:31:40Z','2026-12-20T04:48:29Z')
 def test_wrong_participant_rejected(self):
  r,e=fixture();e['competitions'][0]['competitors'][0]['team']['id']='wrong'
  with self.assertRaisesRegex(ValueError,'participant'):admit(r,e,'2026-12-26T06:31:40Z','2026-12-20T04:48:29Z')
 def test_premature_observation_rejected(self):
  r,e=fixture()
  with self.assertRaisesRegex(ValueError,'final clock'):admit(r,e,'2026-12-24T18:30Z','2026-12-20T04:48:29Z')
 def test_incomplete_state_rejected(self):
  r,e=fixture();e['status']['type']['completed']=False
  with self.assertRaisesRegex(ValueError,'final state'):admit(r,e,'2026-12-26T06:31:40Z','2026-12-20T04:48:29Z')
 def test_signed_line_and_push(self):
  self.assertEqual(outcome('Spread','-8',34,26),1);self.assertEqual(outcome('Spread','-8.5',34,26),2);self.assertEqual(outcome('Total','60',34,26),1)
 def test_stored_score_aggregation(self):
  row={'espn_id':'x','market':'Spread','outcome':'WIN'}
  for model,p in [('P6',.6),('P7',.7),('market',.5)]:
   row[model+'_brier']=(p-1)**2;row[model+'_log_loss']=.1
   if model!='market':row[model+'_half_brier3']=.1;row[model+'_log3']=.1
  result=next(x for x in summarize([row,dict(row,espn_id='y')]) if x['market']=='Spread' and x['metric']=='brier')
  self.assertEqual(result['n'],2);self.assertAlmostEqual(result['P7'],.09);self.assertAlmostEqual(result['P7_minus_market'],-.16)
if __name__=='__main__':unittest.main()
