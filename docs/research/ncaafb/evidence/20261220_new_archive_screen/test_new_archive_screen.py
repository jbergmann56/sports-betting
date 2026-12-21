import shutil,tempfile,unittest
from pathlib import Path
from new_archive_screen import *
class NewArchiveTests(unittest.TestCase):
 def test_original_receipts_and_coverage(self):
  r=audit('new_sources');self.assertEqual((r['daily']['rows'],r['daily']['events']),(350,35))
  self.assertEqual(r['daily']['status_counts'],{'SCORED_EV':71,'EVALUATED_NO_PROBABILITY':276,'UNSCORED':3})
  self.assertTrue(r['daily']['features_identical_to_prior_dec19'])
  self.assertEqual((r['commitment']['contracts'],r['commitment']['events'],r['commitment']['stored_raw_and_calibrated_vectors_checked']),(204,34,408))
  self.assertFalse(r['commitment']['training_bytes_verified']);self.assertFalse(r['commitment']['model_math_replayed']);self.assertEqual(r['prospective_admissions'],0)
 def test_invalid_probability_rejected(self):
  for v in [[.5,.5,.5],[float('nan'),0,1],[-.1,.1,1]]:
   with self.assertRaises(ValueError):valid_vector(v)
 def test_reversed_clock_rejected(self):
  r={'quote_as_of_utc':'2026-12-20T03:00:00+00:00','received_utc':'2026-12-20T03:01:00+00:00','score_utc':'2026-12-20T03:02:00+00:00','candidate_score_utc':'2026-12-20T03:03:00+00:00','start_utc':'2026-12-21T00:00:00+00:00'}
  chronology(r,'2026-12-20T03:04:00+00:00')
  with self.assertRaises(ValueError):chronology(dict(r,start_utc='2026-12-20T03:02:00+00:00'),'2026-12-20T03:04:00+00:00')
 def test_receipt_or_payload_corruption(self):
  for name in ['dec20/run_receipt.json','dec20/all.csv','phase7/lock.json','phase7/calibration.json','phase7/forward.csv','phase7/games.csv']:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'sources';shutil.copytree('new_sources',p)
    with (p/name).open('a') as f:f.write('changed')
    with self.assertRaises(ValueError):audit(p)
 def test_distinct_event_ids_preserved(self):
  r=audit('new_sources');self.assertEqual({x['event_id'] for x in r['daily_only_event_ids']},{'34683635','35178426'});self.assertEqual({x['event_id'] for x in r['commitment_only_event_ids']},{'34935595'})
if __name__=='__main__':unittest.main()
