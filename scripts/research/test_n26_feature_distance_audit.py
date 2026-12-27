import math,unittest
from n26_feature_distance_audit import nearest,summary

class DistanceTests(unittest.TestCase):
    def test_explicit_reflection_scalar_oracle(self):
        q=[[3,50],[-12,47]];r=[[-4,49],[10,55],[0,60]]
        expected=[min(math.hypot(s-sign*a,p-b)/5 for a,b in r for sign in (-1,1)) for s,p in q]
        self.assertEqual(nearest(q,r,['q1','q2'],['a','b','c'],chunk=1),expected)
    def test_own_reflection_is_excluded(self):
        self.assertEqual(nearest([[10,50]],[[10,50],[0,50]],['a'],['a','b']),[2])
        with self.assertRaises(ValueError):nearest([[10,50]],[[10,50]],['a'],['a'])
    def test_distinct_game_with_same_features_may_be_zero(self):
        self.assertEqual(nearest([[1,50]],[[1,50],[1,50]],['a'],['a','b']),[0])
    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError):nearest([[float('nan'),50]],[[1,50]],['x'],['a'])
        with self.assertRaises(ValueError):nearest([[1,50]],[[1,50],[2,50]],['x'],['a','a'])
    def test_tail_threshold_is_strict(self):
        r=summary([0,1,2,3],2,3,3)
        self.assertEqual(r['above_support_p95'],1);self.assertEqual(r['above_support_p99'],0)
        self.assertEqual(r['above_support_max'],0)
if __name__=='__main__':unittest.main()
