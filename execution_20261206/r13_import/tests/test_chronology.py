import sys,unittest,tempfile
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from chronology import append_schedule,sha
S=ROOT/'data/feature_audit/cfb_retrospective_schedule.csv';C='2026-11-24T00:00:00Z';O='2026-11-23T00:00:00Z'
class Chronology(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.p=Path(self.t.name);self.s=pd.read_csv(S,dtype={'game_id':str});self.b=self.s.iloc[[0]].copy();self.b.loc[:, 'game_id']='999999999';self.b.loc[:, 'week']=14;self.b.loc[:, 'start_date']='2026-12-05T17:00:00Z';self.b.loc[:, 'completed']=False;self.b[['away_points','home_points']]=float('nan');self.b.loc[:, 'status']='STATUS_SCHEDULED'
    def tearDown(self):self.t.cleanup()
    def runmerge(self,base=S,obs=O,name='out.csv'):
        self.b.to_csv(self.p/'ext.csv',index=False);return append_schedule(base,self.p/'ext.csv',self.p/name,C,obs)
    def test_append_repeat(self):
        h=sha(S);r=self.runmerge();self.assertEqual(r['added'],1);self.assertEqual(sha(S),h);r=self.runmerge(self.p/'out.csv',name='again.csv');self.assertEqual(r['duplicates_skipped'],1)
    def test_correction(self):
        self.b=self.s.iloc[[0]].copy();self.b.loc[:,'away_points']=99
        with self.assertRaisesRegex(ValueError,'correction'):self.runmerge()
    def test_late(self):
        with self.assertRaisesRegex(ValueError,'after cutoff'):self.runmerge(obs='2026-11-25T00:00:00Z')
    def test_duplicate(self):
        self.b=pd.concat([self.b,self.b]);
        with self.assertRaisesRegex(ValueError,'Duplicate extension'):self.runmerge()
    def test_unknown_final(self):
        self.b.loc[:,'completed']=True
        with self.assertRaisesRegex(ValueError,'future scheduled'):self.runmerge()
