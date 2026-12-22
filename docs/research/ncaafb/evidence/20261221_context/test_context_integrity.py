import hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from context_integrity import audit,timed,bundle
class ContextTests(unittest.TestCase):
 def test_original_partial_integrity_is_explicit(self):
  r=audit();self.assertEqual((r['context_game_ids'],r['team_rows'],r['matching_bodies']),(31,62,6));self.assertEqual(set(r['mismatched_bodies']),{'utsa','wm'});self.assertFalse(r['fully_authenticated_context_bundle']);self.assertEqual(r['generic_unverified_participation_rows'],55);self.assertEqual(r['annotation_team_counts']['injury'],58)
 def test_corrupt_csv_rejected(self):
  original=Path.read_bytes
  def changed(p):return original(p)+(b'changed' if str(p)=='context_originals/review/team_context.csv' else b'')
  with patch.object(Path,'read_bytes',changed):
   with self.assertRaisesRegex(ValueError,'CSV hash'):audit()
 def test_changed_matching_body_is_flagged(self):
  original=Path.read_bytes
  def changed(p):return original(p)+(b'changed' if str(p)=='context_originals/sources/bay.html' else b'')
  with patch.object(Path,'read_bytes',changed):self.assertEqual(set(audit()['mismatched_bodies']),{'utsa','wm','bay'})
 def test_changed_metadata_rejected(self):
  original=Path.read_text
  def changed(p,*a,**k):
   t=original(p,*a,**k)
   if str(p)=='context_originals/sources/bay.json':
    j=json.loads(t);j['observed']='2030-01-01T00:00:00Z';return json.dumps(j)
   return t
  with patch.object(Path,'read_text',changed):
   with self.assertRaisesRegex(ValueError,'metadata differs'):audit()
 def test_clock_bounds(self):
  self.assertTrue(timed('2026-12-20T00:00:00Z','2026-12-20T10:00:00-06:00','2026-12-21T00:00:00Z'))
  self.assertFalse(timed('2026-12-20T00:00:00Z','2026-12-19T23:59:59Z','2026-12-21T00:00:00Z'))
  self.assertFalse(timed('2026-12-20T00:00:00Z','2026-12-21T00:00:00Z','2026-12-21T00:00:00Z'))
 def test_bundle_filename_order_oracle(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'b').write_bytes(b'B');(p/'a').write_bytes(b'A');expected=hashlib.sha256((hashlib.sha256(b'A').hexdigest()+hashlib.sha256(b'B').hexdigest()).encode()).hexdigest();self.assertEqual(bundle(p),expected)
if __name__=='__main__':unittest.main()
