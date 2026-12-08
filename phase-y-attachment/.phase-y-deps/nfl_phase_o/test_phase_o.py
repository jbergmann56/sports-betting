import csv,unittest,math,collections,json
from pathlib import Path
ROOT=Path('/mnt/data/nfl_phase_o');OLD=Path('/mnt/data/nfl_phase_n')
def read(p):
 with open(p,newline='') as f:return list(csv.DictReader(f))
class SecondSnapshotTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.quotes=read(ROOT/'BOVADA_NFL_WEEK12_SECOND_OBSERVED_QUOTES_20261124.csv')
  cls.scores=read(ROOT/'BOVADA_WEEK12_SECOND_192_MODEL_SCORES.csv')
  cls.old=read(OLD/'BOVADA_NFL_WEEK12_192_CHAMPION_CHALLENGER_RESEARCH_SCORES.csv')
  cls.idx={(r['game_key'],r['market'],r['side'],r['model_version']):r for r in cls.old}
 def test_quote_coverage(self):
  self.assertEqual(len(self.quotes),96)
  self.assertEqual(len({(r['game_key'],r['market'],r['side']) for r in self.quotes}),96)
  self.assertEqual(len({r['game_key'] for r in self.quotes}),16)
 def test_models(self):
  self.assertEqual(collections.Counter('Champion' if 'CHAMPION' in r['model_version'] else 'Challenger' for r in self.scores),{'Champion':96,'Challenger':96})
 def test_changed_sides(self):
  self.assertEqual(collections.Counter(r['change_status'] for r in self.quotes),{'UNCHANGED':88,'NEW_PRICE':4,'NEW_HANDICAP':4})
 def test_no_missing_valuations(self):
  self.assertTrue(all(all(r[k] not in ('',None) for k in ('p_win','p_push','p_loss','ev','full_kelly','model_name','segment','segment_total_pnl','segment_pnl_per_bet')) for r in self.scores))
 def test_same_forecast_signatures(self):
  for r in self.scores:
   o=self.idx[r['game_key'],r['market'],r['side'],r['model_version']]
   self.assertEqual(r['forecast_signature'],o['forecast_signature'])
 def test_price_coherence(self):
  for r in self.scores:
   p,pu,l=[float(r[k]) for k in ['p_win','p_push','p_loss']]
   b=float(r['odds_american'])/100 if float(r['odds_american'])>0 else 100/abs(float(r['odds_american']))
   self.assertAlmostEqual(p+pu+l,1,places=8)
   self.assertAlmostEqual(p*b-l,float(r['ev']),places=8)
 def test_exact_mirrors(self):
  pairs=collections.defaultdict(dict)
  for r in self.scores:pairs[(r['game_key'],r['market'],r['model_version'])][r['side']]=r
  self.assertEqual(len(pairs),96)
  for (game,mkt,mod),sides in pairs.items():
   a,b= [('Home','Away') if mkt!='Total' else ('Over','Under')][0]
   self.assertAlmostEqual(float(sides[a]['p_win']),float(sides[b]['p_loss']),places=8)
   self.assertAlmostEqual(float(sides[a]['p_push']),float(sides[b]['p_push']),places=8)
 def test_ev_changes(self):
  for r in self.scores:
   self.assertAlmostEqual(float(r['delta_ev']),float(r['ev'])-float(r['previous_bovada_ev']),places=8)
   if r['contract_change']=='UNCHANGED':self.assertAlmostEqual(float(r['delta_ev']),0,places=8)
 def test_crossings(self):
  ctr=collections.Counter(r['new_positive_ev_status'] for r in self.scores)
  self.assertEqual(ctr,{'STILL_POSITIVE_EV':52,'STILL_NONPOSITIVE':138,'LOST_POSITIVE_EV':2})
  self.assertEqual({r['game_key'] for r in self.scores if r['new_positive_ev_status']=='LOST_POSITIVE_EV'},{'2026_12_SEA_SF'})
 def test_no_bet_authorization(self):
  self.assertTrue(all(r['bet_authorized']=='False' and 'RESEARCH' in r['probability_status'] for r in self.scores))
 def test_model_separate_from_tier(self):
  self.assertTrue(all(r['original_tier']=='NOT_ASSIGNED_NEW_WEEK' for r in self.scores))
 def test_pnl_completeness(self):
  self.assertEqual(len(read(ROOT/'dependencies/NFL_WEEK11_ALL_144_RESEARCH_SETTLEMENT_20261124.csv')),144)
  self.assertTrue(all(int(r['segment_settled_bets'])>0 and r['current_actual_pnl']=='' for r in self.scores))
 def test_files(self):
  self.assertTrue((ROOT.parent/'NFL_WEEK12_BOVADA_SECOND_REFRESH_PNL_20261124.xlsx').stat().st_size>50000)
if __name__=='__main__':unittest.main(verbosity=2)
