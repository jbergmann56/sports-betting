import unittest,copy
from n27_early_receipt_audit import compare,reviews,checked
class ReceiptTests(unittest.TestCase):
 def test_same_model_does_not_hide_changed_inputs(self):
  a=dict(release='P6',model_sha256='m',inputs={'code':'a'},outputs={'model':'m'})
  b=copy.deepcopy(a);b['inputs']['code']='b'
  self.assertFalse(compare(a,b)['inputs']['code']['same'])
  b['model_sha256']='other'
  with self.assertRaises(ValueError):compare(a,b)
 def test_empty_initial_observation_cannot_certify_possession(self):
  a=dict(lock='l',version='NCAAFB_P7_JOINT_TILT_20261219_V1',production='NO',states={'AWAITING_NEW_SNAPSHOT':34},settled_sides=0,markets=[],observations=[],checked='2026-12-20T04:48:29+00:00',hashes={'games.csv':'a'})
  b=copy.deepcopy(a);b.update(states={'PENDING':34},checked='2026-12-20T04:52:33+00:00',observations=[{'observed':'2026-12-20T04:52:09+00:00'}])
  self.assertFalse(reviews(a,b,'l')['independent_possession_verified'])
  b['states']['PENDING']=35
  with self.assertRaises(ValueError):reviews(a,b,'l')
 def test_settled_results_not_accepted_as_initial_review(self):
  a=dict(lock='l',version='NCAAFB_P7_JOINT_TILT_20261219_V1',production='NO',states={'PENDING':34},settled_sides=1,markets=[])
  with self.assertRaises(ValueError):reviews(a,a,'l')
if __name__=='__main__':unittest.main()
