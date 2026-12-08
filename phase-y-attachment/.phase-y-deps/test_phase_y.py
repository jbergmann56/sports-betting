#!/usr/bin/env python3
"""Research quote repricer source-parity and fail-closed QA; never authorizes wagering."""
import csv,sys,tempfile,unittest,math,hashlib,copy
from collections import Counter
from pathlib import Path
BASE=Path(__file__).resolve().parent
SRC=BASE/'nfl_phase_o'
sys.path.insert(0,str(SRC/'phaseg'/'dependencies'))
from score_snapshot import rescore,parse_quote

def read(p):
    with Path(p).open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))

class PhaseYTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o=read(SRC/'BOVADA_WEEK12_SECOND_192_MODEL_SCORES.csv')
        cls.y=read(BASE/'NFL_PHASE_Y_MODEL_RESEARCH_192_20261124.csv')
        cls.q=read(BASE/'NFL_PHASE_Y_PUBLIC_BOARD_96_UNVERIFIED_20261124.csv')
    def test_coverage_and_model_versions(self):
        self.assertEqual(len(self.y),192)
        self.assertEqual(len({(r['game_key'],r['market'],r['side']) for r in self.y}),96)
        self.assertEqual(Counter(r['model_name'] for r in self.y), {'Champion':96,'Slope challenger':96})
        self.assertEqual(len({r['game_key'] for r in self.y}),16)
    def test_quote_has_no_executable_market_timestamp(self):
        self.assertEqual({r['market_quote_time_utc'] for r in self.q},{'NOT_PUBLISHED'})
        self.assertEqual({r['authorization'] for r in self.y},{'NO'})
        self.assertEqual({r['original_tier'] for r in self.y},{'NOT_ASSIGNED_NEW_WEEK'})
    def test_probability_push_coherence(self):
        for r in self.y:
            vals=[float(r[x]) for x in ('p_win','p_push','p_loss')]
            self.assertAlmostEqual(sum(vals),1,places=10)
            p=int(r['odds_american']);b=p/100 if p>0 else 100/abs(p)
            self.assertAlmostEqual(float(r['ev']),vals[0]*b-vals[2],places=9)
            self.assertAlmostEqual(float(r['current_research_ev']),float(r['ev']),places=10)
    def test_same_handicap_does_not_shift_probability(self):
        prior={(x['game_key'],x['market'],x['side'],x['model_version']):x for x in self.o}
        for r in self.y:
            k=(r['game_key'],r['market'],r['side'],r['model_version']);old=prior[k]
            self.assertEqual(old['forecast_signature'],r['forecast_signature'])
            if r['quote_change_class']!='MOVED_HANDICAP':
                for field in ('p_win','p_push','p_loss'):
                    self.assertAlmostEqual(float(old[field]),float(r[field]),places=10)
    def test_moved_handicap_push_probability_recomputed(self):
        prior={(x['game_key'],x['market'],x['side'],x['model_version']):x for x in self.o}
        moved=[x for x in self.y if x['quote_change_class']=='MOVED_HANDICAP']
        self.assertEqual(len(moved),52)
        self.assertTrue(any(abs(float(x['p_push'])-float(prior[(x['game_key'],x['market'],x['side'],x['model_version'])]['p_push']))>1e-5 for x in moved))
    def test_already_frozen_original_replay_parity(self):
        with tempfile.TemporaryDirectory() as d:
            result=Path(d)/'from_unchanged_original.csv'
            rescore(str(SRC/'NORMALIZED_SECOND_SNAPSHOT.csv'),None,
                    str(SRC/'dependencies'/'forecasts.csv'),
                    str(SRC/'dependencies'/'NFL_2026_HISTORY_WEEK11_ALL_FINALS_STAGED.csv'),str(result))
            past={(x['game_key'],x['market'],x['side'],x['model_version']):x for x in read(result)}
            old={(x['game_key'],x['market'],x['side'],x['model_version']):x for x in self.o}
            self.assertEqual(set(past),set(old))
            for key,x in past.items():
                self.assertEqual(x['forecast_signature'],old[key]['forecast_signature'])
                for fld in ('p_win','p_push','p_loss','ev','full_kelly'):
                    self.assertAlmostEqual(float(x[fld]),float(old[key][fld]),places=9)
    def test_reject_missing_market_side(self):
        input_rows=read(BASE/'NFL_PHASE_Y_SCORING_INPUT_96_20261124.csv')[:-1]
        with tempfile.TemporaryDirectory() as d:
            fn=Path(d)/'partial.csv'
            with fn.open('w',newline='') as f:
                w=csv.DictWriter(f,input_rows[0]);w.writeheader();w.writerows(input_rows)
            with self.assertRaisesRegex(ValueError,'expected 6 contracts'):
                parse_quote(str(fn))
    def test_reject_mismatched_spread_direction(self):
        rows=read(BASE/'NFL_PHASE_Y_SCORING_INPUT_96_20261124.csv')
        for r in rows:
            if r['game_key']=='2026_12_GB_LA' and r['market']=='Spread' and r['side']=='Home':
                r['line']='-1.5';break
        with tempfile.TemporaryDirectory() as d:
            fn=Path(d)/'bad.csv'
            with fn.open('w',newline='') as f:
                w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
            with self.assertRaisesRegex(ValueError,'inconsistent handicaps'):
                parse_quote(str(fn))
    def test_empty_cash_remains_unattributed(self):
        self.assertTrue(all(r['current_version_actual_pnl_usd']=='' for r in self.y))
        self.assertTrue(all(r['historical_actual_pnl_usd']=='' for r in self.y))
        self.assertEqual(Counter(r['no_bet_status'] for r in self.y),{
            'BLOCKED_NO_INDEPENDENT_PROVIDER_TIMESTAMP_OR_PRODUCTION_MODEL_CERTIFICATION':192})

if __name__=='__main__':unittest.main(verbosity=2)
