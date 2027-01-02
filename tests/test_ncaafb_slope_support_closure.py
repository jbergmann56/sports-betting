import io,unittest,zipfile,warnings
from scripts.research.ncaafb_slope_support_closure import audit,inputs,archive,shared
class SlopeSupportClosureTests(unittest.TestCase):
 def test_original_dependency_closure_and_no_execution(self):
  r=audit(*inputs());self.assertEqual(len(r['previously_missing_restored']),4);self.assertEqual(len(r['shared_members_byte_identical']),4);self.assertEqual(r['saved_row_counts_not_new_samples']['slope_calibration_oct23/outer_predictions.csv'],78);self.assertFalse(r['archived_analysis_executed'])
 def test_source_corruption_rejected(self):
  a,b=inputs()
  with self.assertRaisesRegex(ValueError,'archive pin'):audit(a+b' ',b)
 def test_duplicate_archive_member_rejected(self):
  raw=io.BytesIO()
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',UserWarning)
   with zipfile.ZipFile(raw,'w') as z:z.writestr('x','a');z.writestr('x','b')
  with self.assertRaisesRegex(ValueError,'duplicate archive'):archive(raw.getvalue())
 def test_shared_source_conflict_rejected(self):
  def z(s):
   b=io.BytesIO()
   with zipfile.ZipFile(b,'w') as out:out.writestr('same.csv',s)
   return archive(b.getvalue())
  self.assertEqual(shared(z('a'),z('a')),['same.csv'])
  with self.assertRaisesRegex(ValueError,'shared member differs'):shared(z('a'),z('b'))
if __name__=='__main__':unittest.main()
