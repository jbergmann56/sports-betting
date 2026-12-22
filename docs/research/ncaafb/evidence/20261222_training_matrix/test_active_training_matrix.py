import copy,json,unittest
from pathlib import Path
from unittest.mock import patch
import active_training_matrix as a
import numpy as np
class TrainingMatrix(unittest.TestCase):
    def setUp(self):
        self.m=a.helper();self.training=a.rows(Path('historical_inputs/training.csv'));self.schedules={y:a.rows(Path('historical_inputs/schedule_'+y+'.csv')) for y in {r['year'] for r in self.training}}
    def test_original_reconstruction(self):
        r,b=a.audit();self.assertEqual((r['training_rows'],r['masked_targets'],r['rating_feature_systems']),(274,274,84));self.assertEqual(a.sha(b),r['matrix_sha256_derived']);self.assertEqual(len(json.loads(b)),274)
    def test_duplicate_identity_rejected(self):
        with self.assertRaisesRegex(ValueError,'Duplicate training'):a.reconstruct(self.training+[self.training[0]],self.schedules,self.m)
    def test_target_leak_rejected(self):
        s=copy.deepcopy(self.schedules);next(r for r in s['2015'] if r['week']=='16')['away_points']='1'
        with self.assertRaisesRegex(ValueError,'Unmasked'):a.reconstruct(self.training,s,self.m)
    def test_inherited_feature_mutation(self):
        t=copy.deepcopy(self.training);t[0]['srs']=str(float(t[0]['srs'])+1)
        with self.assertRaisesRegex(ValueError,'feature drift'):a.reconstruct(t,self.schedules,self.m)
    def test_corrupt_input_rejected(self):
        original=Path.read_bytes
        def read(p):
            b=original(p);return b+b' ' if p.name=='training.csv' else b
        with patch.object(Path,'read_bytes',read),self.assertRaisesRegex(ValueError,'input pin'):a.audit()
    def test_derived_matrix_order_sensitive(self):
        r,b=a.audit();v=json.loads(b);changed=(json.dumps(list(reversed(v)),separators=(',',':'),sort_keys=True)+'\n').encode();self.assertNotEqual(a.sha(changed),r['matrix_sha256_derived'])
    def test_gradient_independent_finite_difference(self):
        x=np.array([[1.,2.],[-2.,1.],[.5,-1.]]);y=np.array([3.,-1.,2.]);b=np.array([.2,-.1]);eps=1e-6
        def objective(c):return float(np.logaddexp(0,x@c).sum()-(y>0)@(x@c)+.5*c@c)
        numeric=np.array([(objective(b+eps*np.eye(2)[i])-objective(b-eps*np.eye(2)[i]))/(2*eps) for i in range(2)])
        self.assertAlmostEqual(a.equation_residuals(x,y,[0.,0.],b)['ridge_logistic_gradient_max_abs'],float(np.max(abs(numeric))),places=8)
if __name__=='__main__':unittest.main()
