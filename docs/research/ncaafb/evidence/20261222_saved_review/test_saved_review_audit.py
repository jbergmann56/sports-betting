import copy,json,unittest
from pathlib import Path
from unittest.mock import patch
import saved_review_audit as a
class SavedReview(unittest.TestCase):
    def setUp(self):
        self.report=json.loads(Path('review_originals/review.json').read_bytes());self.games=a.rows(Path('review_originals/games.csv'));self.forward=a.rows(Path('forward_originals/forward.csv'));self.receipt=json.loads(Path('forward_originals/receipt.json').read_bytes())
    def test_original_null_metrics_and_pending(self):
        r=a.audit();self.assertEqual(r['states'],{'AWAITING_NEW_SNAPSHOT':31});self.assertIsNone(r['metrics']);self.assertEqual(r['verified_games'],0)
    def test_duplicate_and_changed_identity(self):
        for g in [self.games+[self.games[0]],[dict(self.games[0],espn_id='wrong')]+self.games[1:]]:
            with self.assertRaises(ValueError):a.validate(self.report,g,self.forward,self.receipt)
    def test_unsupported_metric_and_source_claims(self):
        for key,value in [('metrics',{'brier':0}),('verified',1),('sources',[{'observed':'unknown'}])]:
            r=copy.deepcopy(self.report);r[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):a.validate(r,self.games,self.forward,self.receipt)
    def test_corrupt_games_rejected(self):
        original=Path.read_bytes
        def read(p):
            b=original(p);return b+b' ' if str(p)=='review_originals/games.csv' else b
        with patch.object(Path,'read_bytes',read),self.assertRaisesRegex(ValueError,'Games payload'):a.audit()
    def test_clock_and_grade_faults(self):
        r=copy.deepcopy(self.report);r['checked']=self.receipt['sealed']
        with self.assertRaisesRegex(ValueError,'clock'):a.validate(r,self.games,self.forward,self.receipt)
        g=copy.deepcopy(self.games);g[0]['state']='FINAL';r=copy.deepcopy(self.report);r['states']={'FINAL':1,'AWAITING_NEW_SNAPSHOT':30}
        with self.assertRaisesRegex(ValueError,'source-free'):a.validate(r,g,self.forward,self.receipt)
if __name__=='__main__':unittest.main()
