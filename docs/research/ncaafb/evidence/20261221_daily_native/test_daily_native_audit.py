import json,shutil,tempfile,unittest
from pathlib import Path
from daily_native_audit import audit
class DailyNativeTests(unittest.TestCase):
 def test_original_all_rows(self):
  r=audit();self.assertEqual((r['model_rows_matched'],r['distinct_model_quote_keys'],r['model_events']),(350,210,35));self.assertEqual(r['missing_probability_rows'],279);self.assertFalse(r['prospective_admissions'])
 def test_manifest_cannot_replace_attempt_clocks(self):
  r=audit();self.assertEqual(r['manifest_declared_skew_seconds'],0);self.assertEqual(r['actual_attempt_skew_seconds'],298);self.assertFalse(r['manifest_range_matches_all_attempts']);self.assertEqual(r['source_attempt_counts'],{'20261220T130010Z_3a589b:0004':350})
 def test_corrupt_payload_rejected(self):
  for name in ['quotes.csv','0004_NCAAFB_v2_league_prematch.body']:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'native';shutil.copytree('daily_native',p)
    with (p/name).open('a') as f:f.write('changed')
    with self.assertRaises(ValueError):audit(p)
 def test_changed_native_time_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'native';shutil.copytree('daily_native',p);m=p/'0004_NCAAFB_v2_league_prematch.meta.json';j=json.loads(m.read_text());j['snapshot_as_of_utc']='2026-12-20T13:00:05+00:00';m.write_text(json.dumps(j))
   with self.assertRaisesRegex(ValueError,'Date/Age'):audit(p)
 def test_changed_selection_receipt_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'daily';shutil.copytree('new_sources/dec20',p);m=p/'run_receipt.json';j=json.loads(m.read_text());j['capture']='wrong';m.write_text(json.dumps(j))
   with self.assertRaisesRegex(ValueError,'Receipt hash'):audit(daily=p)
if __name__=='__main__':unittest.main()
