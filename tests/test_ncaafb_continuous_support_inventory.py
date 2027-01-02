import unittest
from scripts.research.ncaafb_continuous_support_inventory import audit,inputs,posterior
class ContinuousSupportTests(unittest.TestCase):
 def test_archived_links_grid_and_execution_boundary(self):
  r=audit(inputs());self.assertEqual(len(r['input_hash_links']),3);self.assertEqual(r['posterior']['rows'],14400);self.assertEqual(r['immediate_dependencies_missing'],[]);self.assertFalse(r['archived_code_executed']);self.assertEqual(len(r['referenced_outer_analysis_members_missing']),4)
 def test_byte_corruption_rejected(self):
  with self.assertRaisesRegex(ValueError,'source pin'):audit(inputs()+b' ')
 def test_posterior_grid_duplicates_and_missing_pairs_rejected(self):
  b=b'Intercept,Slope,PosteriorWeight\n0,0,0.25\n0,1,0.25\n1,0,0.25\n1,1,0.25\n';self.assertEqual(posterior(b)['rows'],4)
  for x in [b+b'0,0,0\n',b.replace(b'1,1,0.25\n',b'')]:
   with self.assertRaisesRegex(ValueError,'grid'):posterior(x)
 def test_invalid_weights_and_mass_rejected(self):
  for w,msg in [('nan','invalid posterior'),('-1','invalid posterior'),('0.9','weight sum')]:
   with self.assertRaisesRegex(ValueError,msg):posterior(('Intercept,Slope,PosteriorWeight\n0,0,'+w+'\n').encode())
if __name__=='__main__':unittest.main()
