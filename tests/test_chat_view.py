"""Synthetic unit tests; no private fixtures or nonstandard packages required."""
import copy
import importlib.util
import os
from pathlib import Path
import unittest
from gambling.betsheets.nfl.chat_view import build,select

@unittest.skipUnless(os.environ.get('NFL_FROZEN_EXPORT'), 'requires private frozen export via NFL_FROZEN_EXPORT')
class ChatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=Path(os.environ['NFL_FROZEN_EXPORT'])
        spec=importlib.util.spec_from_file_location('frozen_export',path);cls.frozen=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.frozen)
    def setUp(self):
        base=dict(tip_ct='2026-11-29 12:00 CT',event_id='2026_12_TEN_JAX',game_key='2026_12_TEN_JAX',matchup='TEN @ JAX',market='Moneyline',side='Away',bet='TEN ML',line='',odds='575',tier='Research',segment='example',status='CONDITIONAL_EV_ONLY_PUSH_UNAVAILABLE',feature_scope='pregame freshness unverified',source_action='RESEARCH_POSITIVE_EV',authorization='NOT_CERTIFIED',conditional_ev='.159',ev='',proxy_ev='',p_push='',nfelo_ev='',nfelo_binary_diagnostic_ev='.10',nfelo_status='BINARY_DIAGNOSTIC_ONLY',full_kelly='.02',adjusted_kelly='',cash_bets='',cash_pnl='',cash_pnl_per_bet='',actual_coverage='Exact ticket attribution unavailable',paper_bets='38',paper_pnl='3.51',paper_pnl_per_bet=str(3.51/38),paper_coverage='CHAMPION_MARKET_POLICY_ONLY',adjusted_kelly_status='UNAVAILABLE')
        self.rows=[dict(base,role='CHAMPION',model='C',conditional_ev='-.02'),dict(base,role='CHALLENGER',model='H')]
        self.report=dict(model_rows=2,contracts=1,positive_records=1,blocked_rows=0,previous_supplied=False,status='RESEARCH_REPLAY_NOT_CERTIFIED',slate_date='2026-11-29')
    def view(self):return build(self.rows,self.frozen,self.report)
    def test_only_positive(self):self.assertEqual([r['signal_model'] for r in self.view()['rows']],['CHALLENGER'])
    def test_comparison_preserved(self):self.assertEqual(self.view()['rows'][0]['champ_ev'],-.02)
    def test_cash_not_paper(self):
        r=self.view()['rows'][0];self.assertIsNone(r['cash_pnl']);self.assertEqual(r['paper_pnl'],3.51);self.assertIsNone(r['nfelo_ev']);self.assertIsNone(r['adjusted_kelly'])
    def test_basis(self):self.assertEqual(self.view()['rows'][0]['ev_basis'],'CONDITIONAL_DECISIVE')
    def test_filters(self):
        p=self.view();self.assertEqual(len(select(p,'CHALLENGER','Moneyline')[1]),1);self.assertEqual(select(p,'CHAMPION')[1],[]);self.assertEqual(select(p,market='Spread')[1],[])
    def test_display(self):
        p=self.view();ev_columns=select(p,display='EV')[0];self.assertIn('signal_ev',ev_columns);self.assertIn('ev_basis',ev_columns);self.assertIn('authorization',select(p)[0]);self.assertIn('signal_status',select(p)[0]);self.assertIn('signal_status_reason',select(p)[0]);self.assertIn('source_action',select(p)[0]);self.assertIn('nfelo_ev',ev_columns);self.assertNotIn('paper_pnl',ev_columns);historical=select(p,display='Historical P&L')[0];self.assertIn('cash_pnl',historical);self.assertIn('actual_coverage',historical);self.assertIn('paper_coverage',historical);self.assertIn('adjusted_kelly_status',select(p,display='Kelly')[0])
    def test_authority_and_missing_reasons_are_preserved(self):
        row=self.view()['rows'][0];self.assertEqual(row['source_action'],'RESEARCH_POSITIVE_EV');self.assertEqual(row['authorization'],'NOT_CERTIFIED');self.assertEqual(row['signal_status'],'CONDITIONAL_EV_ONLY_PUSH_UNAVAILABLE');self.assertEqual(row['signal_status_reason'],'pregame freshness unverified');self.assertEqual(row['actual_coverage'],'Exact ticket attribution unavailable');self.assertEqual(row['paper_coverage'],'CHAMPION_MARKET_POLICY_ONLY')
    def test_invalid_filter(self):
        with self.assertRaises(ValueError):select(self.view(),model='unknown')
    def test_zero_excluded(self):
        self.rows[1]['conditional_ev']='0';self.report['positive_records']=0;self.assertEqual(self.view()['rows'],[])
    def test_two_positive(self):
        self.rows[0]['conditional_ev']='.03';self.report['positive_records']=2;self.assertEqual(len(self.view()['rows']),2)
    def test_blocked_ev_rejected(self):
        self.rows[1]['status']='BLOCKED_NO_SCORING'
        with self.assertRaisesRegex(ValueError,'Blocked record'):self.view()
    def test_missing_model(self):
        with self.assertRaises(ValueError):build(self.rows[:1],self.frozen,self.report)
    def test_wrong_count(self):
        self.report['positive_records']=2
        with self.assertRaisesRegex(ValueError,'coverage'):self.view()
    def test_proxy_labeled(self):
        self.rows[1]['proxy_ev']='.12';r=self.view()['rows'][0];self.assertEqual((r['signal_ev'],r['ev_basis']),(.12,'RESEARCH_PUSH_PROXY'))
    def test_exact_basis(self):
        self.rows[1].update(ev='.12',p_push='0');self.assertEqual(self.view()['rows'][0]['ev_basis'],'EXACT_NO_PUSH')
    def test_duplicate_contract(self):
        with self.assertRaises(ValueError):build(self.rows+[self.rows[0]],self.frozen,self.report)
    def test_chronology(self):
        self.rows.extend([dict(r,tip_ct='2026-11-29 11:00 CT',game_key='early',event_id='early') for r in self.rows[:2]])
        self.report.update(contracts=2,model_rows=4,positive_records=2);self.assertEqual([r['game_key'] for r in self.view()['rows']],['early','2026_12_TEN_JAX'])
if __name__=='__main__':unittest.main()
