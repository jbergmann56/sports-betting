import unittest
from n27_input_scope_audit import binding,holdout_scope
class ScopeTests(unittest.TestCase):
 def test_parameter_binding_rejects_wrong_identity(self):
  r=dict(files={'parameters.json':'a'},model_sha256='a',holdout={'n':119})
  p=dict(version='NCAAFB_BOWLS_SRS_PFPA_20261218_R1',production='NO',rows=274)
  self.assertFalse(binding(r,p,'a')['is_p7_tuple_export'])
  with self.assertRaises(ValueError):binding(r,p,'b')
  p['version']='P7'
  with self.assertRaises(ValueError):binding(r,p,'a')
 def test_postseason_rows_do_not_become_complete_tuple_export(self):
  r=holdout_scope([dict(year='2023',id=str(i),srs='1') for i in range(41)])
  self.assertEqual(r['missing_target_rows_if_only_these_ids_used'],374)
  self.assertFalse(r['dedicated_p7_seven_field_tuple_export'])
 def test_duplicate_holdout_id_rejected(self):
  with self.assertRaises(ValueError):holdout_scope([dict(year='2023',id='a')]*2)
if __name__=='__main__':unittest.main()
