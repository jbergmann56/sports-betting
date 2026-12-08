import sys,unittest,tempfile,json,hashlib
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from provider_finals import reconcile
from sports_platform.ingestion.espn_capture import normalize
S=ROOT/'data/feature_audit/cfb_retrospective_schedule.csv';C='2026-11-24T00:00:00Z';O='2026-11-23T00:00:00Z'
class Provider(unittest.TestCase):
    def fixture(self,p):
        s=pd.read_csv(S);x=s.iloc[0];s.loc[0,['completed','away_points','home_points']]=[False,float('nan'),float('nan')];s.to_csv(p/'s.csv',index=False)
        e={'id':str(x.game_id),'date':x.start_date,'status':{'type':{'completed':True,'state':'post','name':'STATUS_FINAL'}},'competitions':[{'competitors':[{'homeAway':side,'team':{'id':str(int(x[side+'_id'])),'shortDisplayName':x[side+'_team']},'score':str(int(x[side+'_points']))} for side in ('away','home')]}]}
        raw=json.dumps({'leagues':[{'slug':'college-football'}],'events':[e]}).encode();rows,meta=normalize(raw,'NCAAFB',O,C)
        (p/'raw.json').write_bytes(raw);(p/'receipt.json').write_text(json.dumps(meta));(p/'finals.json').write_text(json.dumps(rows));return p/'s.csv'
    def test_merge(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);s=self.fixture(p);a=reconcile(s,p,C,p);self.assertEqual(a['merge']['appended'],1);self.assertEqual(len(a['local_review_ids']),4)
    def test_checksum(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);s=self.fixture(p);(p/'raw.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError,'checksum'):reconcile(s,p,C,p)
    def test_late(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);s=self.fixture(p)
            with self.assertRaises(ValueError):reconcile(s,p,'2026-11-22T00:00:00Z',p)
    def test_finals_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);s=self.fixture(p);(p/'finals.json').write_text('[]')
            with self.assertRaisesRegex(ValueError,'finals mismatch'):reconcile(s,p,C,p)
