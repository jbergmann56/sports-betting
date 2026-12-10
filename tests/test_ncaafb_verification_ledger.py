import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location('ledger',Path(__file__).parents[1]/'scripts/research/ncaafb_verification_ledger.py')
ledger=importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger)

class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.f={'1':{'Away':'LSU (#21)','Home':'Tennessee (#8)','KickoffCT':'2026-11-21T14:30:00-06:00'}}
        self.s={'1':{'AwayFinal':'13','HomeFinal':'27'}}
        self.row={'game_id':'1','matchup':'LSU @ Tennessee','game_date':'2026-11-21','away_final':13,'home_final':27,'source_url':'https://school.example/boxscore','status':'PRIMARY_VERIFIED'}
    def read(self,rows,complete=False):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'ledger.json';p.write_text(json.dumps({'rows':rows}))
            return ledger.load_verification_ledger(p,self.f,self.s,complete)
    def test_valid_complete(self):
        self.assertEqual(set(self.read([self.row],True)[0]),{'1'})
        self.assertEqual(ledger.normalize('Central Florida'),'UCF')
    def test_missing_ledger(self):
        p,s=ledger.load_verification_ledger(None,self.f,self.s)
        self.assertEqual(p,{});self.assertEqual(s['1'],'MISSING_VERIFICATION_ROW')
    def test_missing_row(self):
        self.assertEqual(self.read([])[1]['1'],'MISSING_VERIFICATION_ROW')
        with self.assertRaisesRegex(ValueError,'INCOMPLETE'):self.read([],True)
    def test_secondary_not_primary(self):
        self.assertEqual(self.read([dict(self.row,status='SECONDARY_ONLY')])[0],{})
    def test_duplicate_id(self):
        with self.assertRaisesRegex(ValueError,'DUPLICATE'):self.read([self.row,self.row])
    def test_outside_cohort(self):
        with self.assertRaisesRegex(ValueError,'OUTSIDE'):self.read([dict(self.row,game_id='2')])
    def test_score_conflict(self):
        with self.assertRaisesRegex(ValueError,'SCORE_CONFLICT'):self.read([dict(self.row,away_final=14)])
    def test_identity_conflict(self):
        with self.assertRaisesRegex(ValueError,'IDENTITY'):self.read([dict(self.row,matchup='Tennessee @ LSU')])
    def test_wrong_date(self):
        with self.assertRaisesRegex(ValueError,'DATE'):self.read([dict(self.row,game_date='2026-11-22')])
    def test_invalid_scores(self):
        for x in [True,13.0,'13',None,-1,151]:
            with self.subTest(x=x),self.assertRaisesRegex(ValueError,'SCORE'):self.read([dict(self.row,away_final=x)])
    def test_missing_source(self):
        for x in ['',None,'file:///private','https:///box','https://user:secret@example.org']:
            with self.subTest(x=x),self.assertRaisesRegex(ValueError,'SOURCE'):self.read([dict(self.row,source_url=x)])
    def test_invalid_status(self):
        with self.assertRaisesRegex(ValueError,'STATUS'):self.read([dict(self.row,status='MATCHED')])

if __name__=='__main__':unittest.main()
