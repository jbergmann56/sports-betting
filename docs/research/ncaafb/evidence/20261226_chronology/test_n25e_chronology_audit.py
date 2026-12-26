import hashlib,json,tempfile,unittest
from pathlib import Path
import pandas as pd
from n25e_chronology_audit import stamp,prior_rows,manifest_check
class ChronologyTests(unittest.TestCase):
 def test_requires_timezone(self):
  with self.assertRaises(ValueError):stamp('2026-11-02T10:00:00')
 def test_offset_equivalence(self):
  self.assertEqual(stamp('2026-11-08T21:31:31-06:00'),stamp('2026-11-09T03:31:31Z'))
 def test_excludes_target_future_and_unfinished(self):
  x=pd.DataFrame({'week':[9,10,11,8],'completed':[True,True,True,False],'id':[1,2,3,4]})
  self.assertEqual(prior_rows(x,10).id.tolist(),[1])
 def test_manifest_flags_changed_payload(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'x').write_bytes(b'original');h=hashlib.sha256(b'original').hexdigest();(p/'FILE_HASHES.json').write_text(json.dumps({'x':h}))
   self.assertTrue(manifest_check(p)[0]['match']);(p/'x').write_bytes(b'changed');r=manifest_check(p)[0];self.assertFalse(r['match']);self.assertEqual(r['expected_sha256'],h)
 def test_no_manifest_not_certified_match(self):
  with tempfile.TemporaryDirectory() as d:self.assertEqual(manifest_check(Path(d)),[])
if __name__=='__main__':unittest.main()
