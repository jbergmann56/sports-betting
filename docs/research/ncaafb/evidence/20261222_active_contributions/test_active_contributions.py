import copy,json,math,unittest
from pathlib import Path
from unittest.mock import patch
import active_contributions as a
class Contributions(unittest.TestCase):
    def setUp(self):
        p=Path('forward_originals');self.rows=a.readcsv(p/'forward.csv');self.ex=a.readcsv(p/'excluded.csv');self.params=json.loads((p/'parameters.json').read_bytes());self.training=json.loads(Path('contribution_training_summary.json').read_bytes())
    def test_original_reconciliation(self):
        r=a.audit();self.assertEqual((r['forward_games'],r['equation_cells_checked'],len(r['support_exceptions'])),(31,186,2));self.assertLess(r['max_logit_residual'],1e-12)
    def test_sign_cancellation_and_zero_oracle(self):
        self.assertTrue(a.terms(1,1,[1,-2])['direction_reversal']);self.assertFalse(a.terms(1,1,[1,-1])['direction_reversal']);self.assertFalse(a.terms(0,0,[1,2])['trend_dominates']);self.assertAlmostEqual(a.logit(.75),math.log(3))
    def test_parameter_change_rejected(self):
        p=copy.deepcopy(self.params);p['models']['active']['win'][0]+=.01
        with self.assertRaisesRegex(ValueError,'equation mismatch'):a.analyze(self.rows,self.ex,p,self.training)
    def test_duplicate_and_overlap_rejected(self):
        for rows,ex in [(self.rows+[self.rows[0]],self.ex),(self.rows,self.ex+[self.rows[0]])]:
            with self.assertRaises(ValueError):a.analyze(rows,ex,self.params,self.training)
    def test_payload_corruption_rejected(self):
        original=Path.read_bytes
        def read(p):
            b=original(p);return b+b' ' if p.name=='forward.csv' else b
        with patch.object(Path,'read_bytes',read),self.assertRaisesRegex(ValueError,'Payload pin'):a.audit()
    def test_missing_probability_not_filled(self):
        r=copy.deepcopy(self.rows);r[0]['active_win']=''
        with self.assertRaises(ValueError):a.analyze(r,self.ex,self.params,self.training)
if __name__=='__main__':unittest.main()
