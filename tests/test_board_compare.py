import copy, json, tempfile, unittest, csv, hashlib, os, importlib.util
from pathlib import Path
import unittest
from gambling.betsheets.nfl.board_compare import compare,read_run

@unittest.skipUnless(os.environ.get('NFL_FROZEN_EXPORT'), 'requires private frozen export via NFL_FROZEN_EXPORT')
class CompareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('frozen_export',os.environ['NFL_FROZEN_EXPORT']);cls.f=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.f)
    def setUp(self):
        r=dict(game_key='2026_12_A_B',event_id='2026_12_A_B',matchup='A @ B',tip_ct='2026-11-29 12:00 CT',week='12',market='Spread',side='Away',bet='A +3',line='3',odds='-110',status='CONDITIONAL_EV_ONLY_PUSH_UNAVAILABLE',authorization='NOT_CERTIFIED',conditional_ev='-.02',ev='',proxy_ev='',p_push='',quote_status='USER_PASTED')
        self.p=[dict(r,role='CHAMPION',model='C'),dict(r,role='CHALLENGER',model='H')];self.c=copy.deepcopy(self.p)
        hashes={k:'a'*64 for k in ('history','reference','final_observations')};self.pr=dict(cutoff='2026-11-29T07:00:00-06:00',input_hashes=hashes);self.cr=dict(cutoff='2026-11-29T11:00:00-06:00',input_hashes=hashes.copy())
    def run_compare(self):return compare(self.p,self.c,self.pr,self.cr,self.f)
    def state(self):return next(r for r in self.run_compare()[0] if r['role']=='CHAMPION')['signal_comparison']
    def test_new(self):self.c[0]['conditional_ev']='.03';self.assertEqual(self.state(),'NEW_POSITIVE_SNAPSHOT')
    def test_lost(self):self.p[0]['conditional_ev']='.03';self.assertEqual(self.state(),'NO_LONGER_POSITIVE_SNAPSHOT')
    def test_retained(self):self.p[0]['conditional_ev']=self.c[0]['conditional_ev']='.03';self.assertEqual(self.state(),'POSITIVE_IN_BOTH')
    def test_blocked(self):self.c[0].update(status='BLOCKED_NO_SCORING',conditional_ev='');self.assertEqual(self.state(),'BLOCKED_IN_ONE_OR_BOTH')
    def test_blocked_ev(self):self.c[0]['status']='BLOCKED_NO_SCORING';self.assertRaisesRegex(ValueError,'Blocked row',self.run_compare)
    def test_unavailable(self):self.c[0]['conditional_ev']='';self.assertEqual(self.state(),'EV_UNAVAILABLE_IN_ONE_OR_BOTH')
    def test_line(self):
        for r in self.c:r.update(line='3.5',bet='A +3.5')
        self.assertEqual(self.state(),'DIFFERENT_HANDICAP_OR_SELECTION')
    def test_price(self):
        for r in self.c:r['odds']='-105'
        rows,_=self.run_compare();self.assertTrue(all(r['quote_change']=='PRICE_CHANGED' for r in rows))
    def test_basis(self):self.c[0].update(ev='.03',p_push='0');self.assertEqual(self.state(),'EV_BASIS_CHANGED')
    def test_missing_feature_hashes(self):
        self.pr['input_hashes']={}
        rows,report=self.run_compare()
        self.assertTrue(all(r['signal_comparison']=='FEATURE_INPUTS_UNVERIFIED' and r['ev_delta'] is None for r in rows))
        self.assertFalse(report['same_feature_input_hashes'])
    def test_feature_change(self):self.cr['input_hashes']['history']='b'*64;self.assertEqual(self.state(),'FEATURE_INPUTS_CHANGED')
    def test_model_change(self):self.c[0]['model']='new';self.assertEqual(self.state(),'MODEL_RELEASE_CHANGED')
    def test_reversed(self):self.cr['cutoff']=self.pr['cutoff'];self.assertRaisesRegex(ValueError,'strictly earlier',self.run_compare)
    def test_naive(self):self.cr['cutoff']='2026-11-29T11:00:00';self.assertRaisesRegex(ValueError,'Naive',self.run_compare)
    def test_duplicate(self):self.c.append(self.c[0]);self.assertRaisesRegex(ValueError,'Duplicate',self.run_compare)
    def test_new_and_removed_contract(self):
        for r in self.c:r.update(game_key='2026_12_C_D',event_id='2026_12_C_D',matchup='C @ D')
        rows,_=self.run_compare();self.assertEqual(len(rows),4);self.assertEqual({r['signal_comparison'] for r in rows},{'NOT_ON_PREVIOUS_BOARD','NOT_ON_CURRENT_BOARD'})
    def test_metadata(self):
        for r in self.c:r['tip_ct']='2026-11-29 13:00 CT'
        self.assertEqual(self.state(),'EVENT_METADATA_CHANGED')
    def test_never_certifies(self):self.assertFalse(self.run_compare()[1]['time_certified_signal_changes'])
    def test_hash_rejects(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'ledger.csv').write_text('bad');(p/'run_report.json').write_text(json.dumps(dict(status='RESEARCH_REPLAY_NOT_CERTIFIED',production_authority=False,wagering_authorized=False,verified_payloads=83,output_hashes={'ledger.csv':'0'*64})));self.assertRaisesRegex(ValueError,'Ledger hash mismatch',read_run,p,self.f)
if __name__=='__main__':unittest.main()
