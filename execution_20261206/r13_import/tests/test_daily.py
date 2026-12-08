import sys,unittest,tempfile,json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from daily import run
from refresh_features import extend_schedule
S=ROOT/'data/feature_audit/cfb_retrospective_schedule.csv';B=ROOT/'data/snapshots/20261128/board_normalized.csv';A=ROOT/'data/feature_audit/cfb_board_aliases.csv';C='2026-11-24T00:00:00Z';O='2026-11-27T03:50:00Z'
class Daily(unittest.TestCase):
    def test_replay(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/'run';r=run('2026-11-28',13,B,S,C,O,out,aliases=A,retrospective=True)
            self.assertEqual(r['model_rows'],420);self.assertEqual(r['positive_contracts'],2);self.assertEqual(r['production'],'NO');self.assertFalse(any(k.startswith('paper_') for k in pd.read_csv(out/'all.csv').columns))
    def test_fail_closed(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/'run'
            with self.assertRaises(ValueError):run('2026-11-28',13,B,S,C,O,out)
            self.assertEqual(json.loads((out/'run_receipt.json').read_text())['status'],'FAILED');self.assertFalse((out/'all.csv').exists())
    def test_final_merge(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);s=pd.read_csv(S);r=s.iloc[0];eid=str(r.game_id);a,h=int(r.away_points),int(r.home_points);s.loc[0,['completed','away_points','home_points']]=[False,float('nan'),float('nan')];s.to_csv(p/'schedule.csv',index=False)
            rec={'event_id':eid,'start_utc':r.start_date,'observed_utc':'2026-11-23T00:00:00Z','sport':'NCAAFB','status':'FINAL','provider':'ESPN','away':r.away_team,'home':r.home_team,'away_points':a,'home_points':h};(p/'r.json').write_text(json.dumps([rec]));self.assertEqual(extend_schedule(p/'schedule.csv',p/'r.json',p/'updated.csv',C)['appended'],1);self.assertEqual(extend_schedule(p/'updated.csv',p/'r.json',p/'repeat.csv',C)['appended'],0)
            rec['away_points']=a+1;(p/'r.json').write_text(json.dumps([rec]));
            with self.assertRaisesRegex(ValueError,'Conflicting'):extend_schedule(p/'updated.csv',p/'r.json',p/'conflict.csv',C)
            self.assertFalse((p/'conflict.csv').exists())
            rec['observed_utc']=O;(p/'r.json').write_text(json.dumps([rec]));
            with self.assertRaisesRegex(ValueError,'Unsafe'):extend_schedule(p/'schedule.csv',p/'r.json',p/'late.csv',C)
if __name__=='__main__':unittest.main()
