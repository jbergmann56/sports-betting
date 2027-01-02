import unittest
from scripts.research.ncaafb_nov2_source_versions import audit,inputs,compare
class Nov2SourceTests(unittest.TestCase):
 def test_original_hashes_and_bounded_numeric_changes(self):
  r=audit(*inputs());self.assertEqual(r['original_archive']['manifest_matches'],23);self.assertEqual(r['byte_identical_members'],20)
  f=r['compared_outputs']['results/features_weeks8_10.csv'];self.assertEqual(f['rows'],174);self.assertEqual(f['numeric_cell_differences'],{'SlopeDiff':173,'Z':173});self.assertEqual(f['null_pattern_changes'],0);self.assertEqual(f['other_text_changes'],0)
  p=r['compared_outputs']['results/result_update_provenance.csv'];self.assertEqual(p['changed_keys_excluding_ignored'],0);self.assertEqual(p['ignored_source_path_changes'],110)
 def test_byte_corruption_rejected(self):
  a,b=inputs()
  with self.assertRaisesRegex(ValueError,'source archive pin'):audit(a+b' ',b)
 def test_reordering_and_missingness_remain_distinct(self):
  a=b'id,value\na,1\nb,2\n';b=b'id,value\nb,2\na,1\n';self.assertEqual(compare(a,b,['id'])['changed_keys_excluding_ignored'],0)
  self.assertEqual(compare(a,b.replace(b'a,1',b'a,'),['id'])['null_pattern_changes'],1)
 def test_duplicate_ids_schema_and_population_changes_rejected(self):
  a=b'id,value\na,1\n'
  for b,msg in [(a+b'a,1\n','duplicate key'),(b'id,x\na,1\n','schema'),(b'id,value\nb,1\n','population')]:
   with self.assertRaisesRegex(ValueError,msg):compare(a,b,['id'])
if __name__=='__main__':unittest.main()
