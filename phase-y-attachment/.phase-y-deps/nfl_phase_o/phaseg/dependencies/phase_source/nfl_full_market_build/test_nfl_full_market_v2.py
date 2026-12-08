import csv, copy, hashlib, unittest
from pathlib import Path
from collections import defaultdict
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from nfl_full_market_v2 import *

class FullMarketContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games=load_games(REPAIR/'source'/'games_snapshot.csv')
        cls.history=historical_projection_rows(cls.games,2025)
        cls.current=[r for r in projections(cls.games,[2026]) if r['week']==11]
        cls.contracts=[r for r in load_csv(ROOT/'NFL_WEEK11_ALL_MARKETS_20261122_MORNING_CT.csv') if r['model']=='CHAMPION']
        cls.hash_original=hashlib.sha256((ROOT/'NFL_WEEK11_ALL_MARKETS_20261122_MORNING_CT.csv').read_bytes()).hexdigest()
        cls.scored,cls.fits=score_all_contracts(cls.contracts,cls.current,cls.history)
    def group(self,model=CHAMP):return [x for x in self.scored if x['model_version']==model]
    def test_seventy_two_contracts_per_model(self):
        for model in (CHAMP,SLOPE,MARKET):self.assertEqual(len(self.group(model)),72)
    def test_original_board_is_not_modified(self):
        self.assertEqual(hashlib.sha256((ROOT/'NFL_WEEK11_ALL_MARKETS_20261122_MORNING_CT.csv').read_bytes()).hexdigest(),self.hash_original)
    def test_pass_and_lean_scored(self):
        for tier in ('Pass','Lean','Not scored','A','B+'):
            self.assertTrue(any(r['original_tier']==tier and isinstance(r['ev'],float) for r in self.group()))
    def test_prob_ev_kelly_complete_for_all_models(self):
        for r in self.scored:
            for f in ('p_win','p_push','p_loss','ev','full_kelly'):
                self.assertIsInstance(r[f],float,r)
    def test_probabilities_sum_one(self):
        for r in self.scored:self.assertAlmostEqual(r['p_win']+r['p_push']+r['p_loss'],1.,places=8)
    def test_opposite_sides_consistent(self):
        by=defaultdict(list)
        for r in self.scored:by[(r['game_key'],r['market'],r['model_version'])].append(r)
        self.assertEqual(len(by),36*3)
        for idx,z in by.items():
            self.assertEqual(len(z),2)
            a,b=z
            self.assertAlmostEqual(a['p_push'],b['p_push'],places=9)
            self.assertAlmostEqual(a['p_win']+b['p_win']+a['p_push'],1.,places=8, msg=str(idx))
    def test_ties_below_one_percent_for_all_moneylines(self):
        for r in self.scored:
            if r['market']=='Moneyline':self.assertLess(r['p_push'],0.01)
    def test_no_wager_is_authorized(self):
        self.assertFalse(any(r['bet_authorized'] for r in self.scored))
    def test_scoring_does_not_depend_on_qualifying_tier(self):
        new=copy.deepcopy(self.contracts)
        for r in new:r['original_tier']='Pass'
        a,_=score_all_contracts(new,self.current,self.history)
        for x,y in zip(a,self.scored):
            self.assertAlmostEqual(x['p_win'],y['p_win'])
            self.assertAlmostEqual(x['ev'],y['ev'])
    def test_nfelo_input_never_affects_our_scores(self):
        new,_=score_all_contracts(self.contracts,self.current,self.history,optional_nfelo_rows=[{'fictitious':True}])
        self.assertEqual(new,self.scored)
    def test_source_contract_new_line_not_unscored(self):
        z=[r for r in self.group() if r['game_key']=='2026_11_ARI_KC' and r['bet']=='ARI +15']
        self.assertEqual(len(z),1)
        self.assertEqual(z[0]['change_status'],'NEW_HANDICAP')
        self.assertIsNotNone(z[0]['ev'])
    def test_new_price_changes_ev_but_not_probability(self):
        src=copy.deepcopy(self.contracts)
        row=next(r for r in src if r['game_key']=='2026_11_TB_DET' and r['market']=='Moneyline' and r['side']=='Home')
        row['odds']='-270' if row['odds']!='-270' else '-290'
        new,_=score_all_contracts(src,self.current,self.history)
        def get(xs):return next(r for r in xs if r['game_key']=='2026_11_TB_DET' and r['market']=='Moneyline' and r['side']=='Home' and r['model_version']==CHAMP)
        self.assertAlmostEqual(get(new)['p_win'],get(self.scored)['p_win'])
        self.assertNotAlmostEqual(get(new)['ev'],get(self.scored)['ev'])
    def test_bad_opposite_spreads_rejected(self):
        src=copy.deepcopy(self.contracts)
        c=next(r for r in src if r['game_key']=='2026_11_ARI_KC' and r['market']=='Spread' and r['side']=='Away')
        c['line']='14.5'
        with self.assertRaises(ValueError):score_all_contracts(src,self.current,self.history)
    def test_no_2026_holdout_training(self):
        self.assertTrue(all(r['season']<=2025 for r in self.history))
    def test_clipped_champion_alpha(self):
        self.assertEqual(self.fits['champion']['margin']['used_market_weight'],0.)
        self.assertEqual(self.fits['champion']['total']['used_market_weight'],0.)
    def test_champion_matches_market_baseline_if_alpha_zero(self):
        x=self.group(CHAMP);y=self.group(MARKET)
        for a,b in zip(x,y):
            self.assertAlmostEqual(a['p_win'],b['p_win'])
            self.assertAlmostEqual(a['ev'],b['ev'])
    def test_distribution_mean_anchored(self):
        d,_=weighted_outcome_distribution(self.history,15.,'margin',8.)
        self.assertAlmostEqual(sum(k*v for k,v in d.items()),15.,places=6)
        q=moneyline_novig_home(800,-1400)
        d2=anchor_margin_to_market_moneyline(d,15.,q)
        self.assertAlmostEqual(sum(k*v for k,v in d2.items()),15.,places=6)
        self.assertAlmostEqual(sum(v for k,v in d2.items() if k>0)/(1-d2[0]),q,places=8)
    def test_halfpoint_no_push_and_integer_push(self):
        for r in self.group():
            if r['market']=='Spread' and r['handicap'] is not None and r['handicap']%1:
                self.assertEqual(r['p_push'],0.)
            if r['market']=='Total' and r['handicap'] is not None and r['handicap']%1:
                self.assertEqual(r['p_push'],0.)
    def test_negative_ev_has_zero_full_kelly(self):
        self.assertTrue(any(r['ev']<0 for r in self.group()))
        self.assertTrue(all(r['full_kelly']==0 for r in self.group() if r['ev']<=0))
    def test_kelly_not_authorized(self):
        self.assertTrue(all(r['adjusted_kelly'] is None and not r['bet_authorized'] for r in self.scored))

if __name__=='__main__':unittest.main(verbosity=2)
