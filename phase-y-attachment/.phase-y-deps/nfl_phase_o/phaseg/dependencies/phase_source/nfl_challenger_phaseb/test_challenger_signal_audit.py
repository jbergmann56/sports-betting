import copy, csv, hashlib, tempfile, unittest
from collections import defaultdict
from pathlib import Path
from nfl_challenger_signal_audit import *

class ChallengerPhaseBTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gp=CORE/'nfl_scoring_fix/source/games_snapshot.csv'
        cls.qp=CORE/'NFL_WEEK11_ALL_MARKETS_20261122_MORNING_CT.csv'
        cls.hash_before=(hashlib.sha256(cls.gp.read_bytes()).hexdigest(),hashlib.sha256(cls.qp.read_bytes()).hexdigest())
        cls.games=load_games(cls.gp)
        cls.hist=historical_projection_rows(cls.games,2025)
        cls.details,cls.coefs=backtest(cls.hist)
        cls.summary=score_summary(cls.details,bootstrap_reps=250,seed=42)
        cls.scored,cls.forecasts,cls.fits=current_2026_diagnostics(cls.hist,cls.games,cls.qp)
    def test_scored_all_contracts_in_both_branches(self):
        for model in (AUDIT_CHAMP,AUDIT_SLOPE):
            self.assertEqual(len([r for r in self.scored if r['model_version']==model]),72)
    def test_original_sources_untouched(self):
        self.assertEqual((hashlib.sha256(self.gp.read_bytes()).hexdigest(),hashlib.sha256(self.qp.read_bytes()).hexdigest()),self.hash_before)
    def test_one_rows_per_contract_per_model(self):
        keys={(r['game_key'],r['market'],r['side'],r['model_version']) for r in self.scored}
        self.assertEqual(len(keys),144)
    def test_pass_and_lean_have_valid_ev(self):
        for model in (AUDIT_CHAMP,AUDIT_SLOPE):
            x=[r for r in self.scored if r['model_version']==model]
            for tier in ('Pass','Lean','Not scored','A','B+'):
                self.assertTrue(any(r['original_tier']==tier and isinstance(r['ev'],float) for r in x),tier)
    def test_probabilities_coherent(self):
        self.assertTrue(all(abs(r['p_win']+r['p_push']+r['p_loss']-1)<1e-9 for r in self.scored))
    def test_no_authorized_bets(self):
        self.assertTrue(all(not r['bet_authorized'] and not r['kelly_usable_for_staking'] for r in self.scored))
    def test_no_nfelo_dependency(self):
        import inspect
        src=inspect.getsource(current_2026_diagnostics)
        self.assertNotIn('nfelo_rows',src.lower())
        self.assertTrue(all(r['nfelo_required'] is False for r in self.scored))
    def test_test_data_held_out_from_training(self):
        for r in self.details:self.assertEqual(r['train_through'],r['season']-1)
    def test_2026_excluded_from_history(self):
        self.assertTrue(all(r['season']<=2025 for r in self.hist))
    def test_market_only_reproduces_market_line(self):
        for target in TARGETS:
            f=fit(self.hist,target,'market_only')
            x=forecast(self.hist[:50],target,f)
            self.assertTrue(np.allclose(x,np.array([r[TARGETS[target][0]] for r in self.hist[:50]])))
    def test_slope_model_produces_distinct_probabilities(self):
        p={(r['game_key'],r['market'],r['side']):r for r in self.scored if r['model_version']==AUDIT_CHAMP}
        s={(r['game_key'],r['market'],r['side']):r for r in self.scored if r['model_version']==AUDIT_SLOPE}
        self.assertEqual(set(p),set(s));self.assertGreater(max(abs(p[k]['p_win']-s[k]['p_win']) for k in p),1e-6)
    def test_challenger_vs_market_benchmark_coverage(self):
        self.assertEqual(len(self.details),495*2*4)
        self.assertEqual(len({(r['season'],r['game_id']) for r in self.details}),495)
    def test_realized_results_not_inserted_in_2026(self):
        self.assertTrue(all(r['status']=='DIAGNOSTIC_NOT_VALIDATED' for r in self.scored))
    def test_target_uses_given_quote_market_not_archived_snapshot(self):
        # For current input, market projection exactly equals quoted, opposite-sided handicap.
        groups=defaultdict(list)
        for q in load_csv(self.qp):
            if q['model']=='CHAMPION':groups[q['game_key']].append(q)
        for r in self.forecasts:
            gm,gt,_,_=market_forecast_for_game(groups[r['game_key']])
            self.assertAlmostEqual(r['market_home_margin'],gm)
            self.assertAlmostEqual(r['market_total'],gt)
            self.assertLess(abs(r['research_home_margin']-gm),15) # sanity only
    def test_price_alone_does_not_change_probability(self):
        # Probability depends on game and handicap, not the offered payout.
        with tempfile.TemporaryDirectory() as td:
            quotes=[q for q in load_csv(self.qp)]
            original=next(r for r in self.scored if r['game_key']=='2026_11_TB_DET' and r['bet']=='DET ML' and r['model_version']==AUDIT_SLOPE)
            for q in quotes:
                if q['game_key']=='2026_11_TB_DET' and q['bet']=='DET ML':q['odds']='-215'
            path=Path(td)/'quoted.csv'
            with open(path,'w',newline='') as fh:
                writer=csv.DictWriter(fh,fieldnames=list(quotes[0]));writer.writeheader();writer.writerows(quotes)
            zz,_,_=current_2026_diagnostics(self.hist,self.games,path)
            new=next(r for r in zz if r['game_key']=='2026_11_TB_DET' and r['bet']=='DET ML' and r['model_version']==AUDIT_SLOPE)
            self.assertAlmostEqual(original['p_win'],new['p_win'])
            self.assertNotAlmostEqual(original['ev'],new['ev'])
    def test_changed_handicap_reprices_same_game_contract(self):
        with tempfile.TemporaryDirectory() as td:
            quotes=[q for q in load_csv(self.qp)]
            original=next(r for r in self.scored if r['game_key']=='2026_11_ARI_KC' and r['market']=='Spread' and r['side']=='Away' and r['model_version']==AUDIT_CHAMP)
            for q in quotes:
                if q['game_key']=='2026_11_ARI_KC' and q['market']=='Spread':
                    q['line']=str(fl(q['line'])+(.5 if q['side']=='Away' else -.5))
            path=Path(td)/'quoted.csv'
            with open(path,'w',newline='') as fh:
                writer=csv.DictWriter(fh,fieldnames=list(quotes[0]));writer.writeheader();writer.writerows(quotes)
            zz,_,_=current_2026_diagnostics(self.hist,self.games,path)
            new=next(r for r in zz if r['game_key']=='2026_11_ARI_KC' and r['market']=='Spread' and r['side']=='Away' and r['model_version']==AUDIT_CHAMP)
            self.assertNotAlmostEqual(original['p_win'],new['p_win'])
            self.assertNotAlmostEqual(original['research_margin_center'],new['research_margin_center'])

if __name__=='__main__':unittest.main(verbosity=2)
