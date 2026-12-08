import sys,unittest,tempfile
from pathlib import Path
import pandas as pd,numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from refresh_features import refresh,compute
from render_betsheet import daily_rows
from sports_platform.contracts import utc
S=ROOT/'data/feature_audit/cfb_retrospective_schedule.csv'; C='2026-11-24T00:00:00Z'; O='2026-11-27T03:50:00Z'
class Refresh(unittest.TestCase):
    def test_parity(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'features.csv';r=refresh(S,13,C,O,p,True);self.assertEqual(r['target_rows'],69)
            a=pd.read_csv(p);b=pd.read_csv(ROOT/'data/feature_audit/cfb_retrospective_features.csv');b=b[b.week==13];m=a.merge(b,on='game_id',validate='one_to_one');self.assertEqual(len(m),69)
            for k in ('slope_diff','pfpa','z'):np.testing.assert_allclose(m[k+'_x'],m[k+'_y'],rtol=0,atol=1e-10)
            self.assertEqual(a.provider_crosswalk_missing.sum(),4)
    def test_late_source_rejected(self):
        with self.assertRaisesRegex(ValueError,'observed after cutoff'):compute(S,13,C,O)
    def test_local_ids_rejected(self):
        with self.assertRaisesRegex(ValueError,'Local review IDs'):compute(S,13,C,C)
    def test_naive_timestamp_rejected(self):
        with self.assertRaises(ValueError):utc('2026-11-24T00:00:00')
    def test_paper_removed(self):
        self.assertEqual(daily_rows([{'ev':.1,'paper_pnl':2,'cash_pnl':None}]),[{'ev':.1,'cash_pnl':None}])
if __name__=='__main__':unittest.main()
