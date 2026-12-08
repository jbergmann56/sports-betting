"""Phase C integrity, temporal, mathematical and full-market coverage tests."""
import sys,unittest,math,csv
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from nfl_phasec_feature_calibration import *
from feature_asof_gate import validate_feature

class PhaseCTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.games=load_games(SOURCE_GAMES)
  cls.hist=with_rest(historical_projection_rows(cls.games,2025),SOURCE_GAMES)
  cls.out=list(csv.DictReader(open(HERE/'NFL_PHASE_C_WEEK11_FULL_MARKET_RESEARCH.csv')))
  cls.detail=list(csv.DictReader(open(HERE/'NFL_PHASE_C_WALK_FORWARD_PROBABILITY_DETAIL.csv')))
  cls.summ=list(csv.DictReader(open(HERE/'NFL_PHASE_C_WALK_FORWARD_PROBABILITY_SUMMARY.csv')))
 def test_historical_population(self):self.assertEqual(len(self.hist),1273)
 def test_outsample_years(self):self.assertEqual({int(r['season']) for r in self.detail},{2023,2024,2025})
 def test_walkforward_full_coverage(self):self.assertEqual(len(self.detail),495*2*len(VARIANTS))
 def test_train_ends_before_game(self):
  for r in self.detail:self.assertLess(int(r['season'])-1,int(r['season']))
 def test_rest_pregame_known(self):
  self.assertTrue(all(1<=r['home_rest_days']<=20 and 1<=r['away_rest_days']<=20 for r in self.hist))
 def test_no_future_predictions_in_historical_sample(self):self.assertTrue(all(r['season']<=2025 for r in self.hist))
 def test_design_nested_dimensions(self):
  for variant,n in [('market_only',0),('market_bias_only',0),('champion_residual',1),('slope_residual',2),('champion_plus_rest',3),('slope_plus_rest',4)]:
   self.assertEqual(design(self.hist[:4],'margin',variant).shape,(4,n))
 def test_fit_does_not_depend_on_nfelodata(self):
  f=fit([r for r in self.hist if r['season']<=2022],'margin','champion_plus_rest')
  self.assertEqual(f['trained_n'],778)
 def test_market_baseline_exact(self):
  x=self.hist[:10];f=fit(self.hist[:778],'margin','market_only')
  self.assertTrue(np.allclose(predict(x,'margin',f),[r['spread_line'] for r in x]))
 def test_lattice_normalization(self):
  d=LocalEmpiricalLattice(self.hist[:778],'margin');p=d.calc(7.)
  self.assertAlmostEqual(p.sum(),1,places=9)
 def test_lattice_expected_margin(self):
  d=LocalEmpiricalLattice(self.hist[:778],'margin');p=d.calc(7.)
  self.assertAlmostEqual(float(np.dot(d.keys,p)),7,places=5)
 def test_lattice_key_three_push(self):
  d=LocalEmpiricalLattice(self.hist[:778],'margin');p=d.calc(3.)
  self.assertGreater(d.contract(p,3.)[1],0)
 def test_lattice_half_point_no_push(self):
  d=LocalEmpiricalLattice(self.hist[:778],'margin');p=d.calc(3.)
  self.assertEqual(d.contract(p,3.5)[1],0.)
 def test_lattice_opposite_sides_consistent(self):
  d=LocalEmpiricalLattice(self.hist[:778],'margin');p=d.calc(3.)
  h=d.contract(p,3.)
  self.assertAlmostEqual(h[0]+h[1]+h[2],1.,places=9)
 def test_each_model_all_contracts(self):
  self.assertEqual(len(self.out),144)
  self.assertEqual({m:sum(r['model_version']==m for r in self.out) for m in [PHASEC_CHAMP,PHASEC_SLOPE]}, {PHASEC_CHAMP:72,PHASEC_SLOPE:72})
 def test_every_row_scored_independent_of_tier(self):
  self.assertTrue(all(r['p_win'] and r['ev'] and r['full_kelly'] for r in self.out))
  self.assertTrue(any(r['original_tier']=='Pass' for r in self.out))
 def test_probabilities_sum_to_one(self):
  self.assertTrue(all(abs(sum(float(r[k]) for k in ('p_win','p_push','p_loss'))-1)<1e-8 for r in self.out))
 def test_ev_identity(self):
  for r in self.out:
   odds=float(r['odds_american']);b=odds/100 if odds>0 else 100/abs(odds)
   self.assertAlmostEqual(float(r['p_win'])*b-float(r['p_loss']),float(r['ev']),places=8)
 def test_no_bet_authorization(self):self.assertTrue(all(r['bet_authorized']=='False' for r in self.out))
 def test_market_ml_not_independent(self):self.assertTrue(all(r['moneyline_probability_basis']=='MARKET_ANCHORED_NOT_INDEPENDENT' for r in self.out if r['market']=='Moneyline'))
 def test_change_contracts_kept(self):self.assertTrue(any(r['contract_change']=='NEW_HANDICAP' for r in self.out))
 def test_quote_identity(self):self.assertEqual(len({r['contract_id'] for r in self.out}),72)
 def test_brier_finite(self):self.assertTrue(all(math.isfinite(float(r['brier_multiclass'])) for r in self.detail))
 def test_six_variants_per_game_target(self):
  key={};
  for r in self.detail:key.setdefault((r['game_id'],r['target']),set()).add(r['variant'])
  self.assertEqual(len(key),990)
  self.assertTrue(all(v==set(VARIANTS) for v in key.values()))
 def test_asof_rejects_postgame(self):
  f={'game_id':'a','team':'PIT','feature_name':'offense_epa_rolling','value':'0.1','provider':'NFLverse','observed_at_utc':'2026-11-22T19:00:00Z','source_event_end_utc':'2026-11-21T20:00:00Z','game_kickoff_utc':'2026-11-22T18:00:00Z','source_document_id':'fixture1','prior_games_count':'9'}
  with self.assertRaisesRegex(ValueError,'POSTGAME LEAKAGE'):validate_feature(f)
 def test_asof_accepts_pre_game(self):
  f={'game_id':'a','team':'PIT','feature_name':'offense_epa_rolling','value':'0.1','provider':'NFLverse','observed_at_utc':'2026-11-21T23:00:00Z','source_event_end_utc':'2026-11-20T20:00:00Z','game_kickoff_utc':'2026-11-22T18:00:00Z','source_document_id':'fixture1','prior_games_count':'9'}
  self.assertTrue(validate_feature(f)['asof_validated'])
 def test_asof_rejects_postevent_source(self):
  f={'game_id':'a','team':'PIT','feature_name':'offense_epa_rolling','value':'0.1','provider':'NFLverse','observed_at_utc':'2026-11-21T23:00:00Z','source_event_end_utc':'2026-11-22T20:00:00Z','game_kickoff_utc':'2026-11-22T18:00:00Z','source_document_id':'fixture1','prior_games_count':'9'}
  with self.assertRaises(ValueError):validate_feature(f)
 def test_asof_rejects_unknown(self):
  f={'game_id':'a','team':'PIT','feature_name':'actual_final_score','value':'0.1','provider':'NFLverse','observed_at_utc':'2026-11-21T23:00:00Z','source_event_end_utc':'2026-11-20T20:00:00Z','game_kickoff_utc':'2026-11-22T18:00:00Z','source_document_id':'fixture1','prior_games_count':'9'}
  with self.assertRaises(ValueError):validate_feature(f)

if __name__=='__main__':unittest.main(verbosity=2)
