import io,unittest,warnings,zipfile
from scripts.research.ncaafb_authority_archive_inventory import audit,inputs,archive,provenance
class AuthorityInventoryTests(unittest.TestCase):
 def test_original_manifest_population_and_dependency_gaps(self):
  r=audit(inputs());self.assertTrue(r['football']['manifest_match']);self.assertEqual(r['football']['members'],44)
  self.assertEqual(r['features']['week_counts'],{'8':56,'9':56,'10':62,'11':67})
  self.assertEqual((r['result_provenance']['unique_ids'],r['result_provenance']['redundant_rows'],r['result_provenance']['score_conflicts']),(62,12,0))
  self.assertEqual(r['builder_dependencies_missing'],['results/updated_schedule2026.csv','results/features_weeks8_10.csv'])
 def test_original_byte_corruption_rejected(self):
  with self.assertRaisesRegex(ValueError,'outer source pin'):audit(inputs()+b' ')
 def test_duplicate_member_rejected(self):
  b=io.BytesIO()
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',UserWarning)
   with zipfile.ZipFile(b,'w') as z:z.writestr('x','a');z.writestr('x','b')
  with self.assertRaisesRegex(ValueError,'duplicate archive member'):archive(b.getvalue())
 def test_redundant_evidence_not_independent_and_conflicts_rejected(self):
  r={'game_id':'1','AwayScore':'20','HomeScore':'10'};s=[{'game_id':'1','away_points':'20.0','home_points':'10.0'}]
  self.assertEqual(len(provenance([r,r.copy()],s)),1)
  with self.assertRaisesRegex(ValueError,'conflicting duplicate'):provenance([r,dict(r,HomeScore='11')],s)
  with self.assertRaisesRegex(ValueError,'saved schedule'):provenance([dict(r,AwayScore='21')],s)
if __name__=='__main__':unittest.main()
