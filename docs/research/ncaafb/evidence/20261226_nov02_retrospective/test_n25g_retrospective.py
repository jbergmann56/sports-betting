import json,tempfile,unittest
from decimal import Decimal
from pathlib import Path
from n25g_retrospective import identity,implied,settle,probability,metrics,ingest_finals
class RetrospectiveTests(unittest.TestCase):
 def test_alias_and_unknown(self):
  self.assertTrue(identity('Mississippi (#12)',{'location':'Ole Miss'}));self.assertFalse(identity('Other',{'location':'Ole Miss'}))
 def test_side_and_spread_push(self):
  self.assertEqual(settle('Spread','A','3','A','H','10','13'),0);self.assertEqual(settle('Spread','H','-2.5','A','H','10','13'),Decimal('.5'))
 def test_total_and_ml_refund(self):
  self.assertEqual(settle('Total','Under','50','A','H','20','30'),0);self.assertEqual(settle('Total','Under','51','A','H','20','30'),1);self.assertEqual(settle('ML','A','0','A','H','10','10'),0)
 def test_invalid_selection(self):
  with self.assertRaises(ValueError):settle('ML','X','0','A','H','20','10')
 def test_no_vig_oracle(self):
  a,b=implied(150),implied(-170);self.assertAlmostEqual(a/(a+b),float(Decimal('0.4')/(Decimal('0.4')+Decimal(170)/270)))
 def test_probability_missing_invalid(self):
  for p in ['',0,1,float('nan')]:
   with self.assertRaises(ValueError):probability(p)
 def test_push_excluded_and_brier_oracle(self):
  rows=[dict(game_id='1',market='Spread',settlement='WIN',y=1,champion=.6,challenger=.7,market_p=.5),dict(game_id='2',market='Spread',settlement='PUSH',y=None,champion=.9,challenger=.9,market_p=.5)]
  r=metrics(rows)['Spread'];self.assertEqual(r['n_decisive_games'],1);self.assertEqual(r['pushes'],1);self.assertAlmostEqual(r['brier']['champion'],.16)
 def test_conflicting_final_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   ps=[]
   for i,score in enumerate([10,11]):
    p=Path(d)/str(i);p.write_text(json.dumps({'events':[{'id':'1','competitions':[{'status':{'type':{'completed':True}},'competitors':[{'homeAway':'away','score':str(score),'team':{'id':'a'}},{'homeAway':'home','score':'9','team':{'id':'h'}}]}]}]}));ps.append(p)
   with self.assertRaisesRegex(ValueError,'conflicting final'):ingest_finals(ps)
if __name__=='__main__':unittest.main()
