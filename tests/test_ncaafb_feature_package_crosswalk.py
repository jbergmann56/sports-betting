import io,unittest,zipfile
from scripts.research.ncaafb_feature_package_crosswalk import audit,inputs,rows,ROOT,verify_manifest,semantic
class FeaturePackageTests(unittest.TestCase):
 def test_real_manifest_and_version_boundaries(self):
  r=audit(*inputs());self.assertEqual((r['football_manifest_verified'],r['nov02_internal_manifest']['matching'],len(r['nov02_internal_manifest']['mismatches'])),(70,19,4))
  self.assertEqual(r['nov08_prior_crosswalk']['byte_identical'],43)
  self.assertEqual([v['rows'] for v in r['recovered_dependencies']],[761,174])
  self.assertTrue(r['nov08_prior_crosswalk']['provenance_semantic_multiset_equal'])
 def test_source_byte_corruption_rejected(self):
  a,b=inputs()
  with self.assertRaisesRegex(ValueError,'package pin'):audit(a+b' ',b)
 def test_incorrect_and_duplicate_manifest_entry_rejected(self):
  a,_=inputs();z=zipfile.ZipFile(io.BytesIO(a));m=rows(z.read(ROOT+'FILE_SHA256.csv'));fb=[r.copy() for r in m if r['path'].startswith('NCAAFB/')]
  fb[0]['bytes']='0'
  with self.assertRaisesRegex(ValueError,'manifest mismatch'):verify_manifest(z,fb)
  with self.assertRaisesRegex(ValueError,'duplicate football'):verify_manifest(z,m+[next(r for r in m if r['path'].startswith('NCAAFB/'))])
 def test_semantic_comparison_preserves_multiplicity_and_score_changes(self):
  a=b'game_id,AwayScore,HomeScore,Source\n1,20,10,a\n2,7,3,b\n';b=b'game_id,AwayScore,HomeScore,Source\n2,7,3,x\n1,20,10,y\n'
  self.assertEqual(semantic(a),semantic(b));self.assertNotEqual(semantic(a),semantic(b.replace(b'20',b'21')))
  self.assertNotEqual(semantic(a),semantic(a+b'1,20,10,a\n'))
if __name__=='__main__':unittest.main()
