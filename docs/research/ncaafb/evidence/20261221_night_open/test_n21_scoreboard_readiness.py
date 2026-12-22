import copy,unittest
from pathlib import Path
from unittest.mock import patch
from n21_scoreboard_readiness import audit,states
LOCK={'x':dict(event_id='book-x',start_utc='2026-12-21T16:00:00Z',away_id='a',home_id='h')}
def event():return dict(id='x',date='2026-12-21T16:00:00Z',competitions=[dict(competitors=[dict(homeAway='away',id='a'),dict(homeAway='home',id='h')])],status={'type':dict(name='STATUS_SCHEDULED',completed=False)})
class ReadinessTests(unittest.TestCase):
 def test_original_counts_and_non_target_finals(self):
  r=audit();self.assertEqual((r['locked_events'],r['locked_contracts'],r['source_event_count']),(34,204,47));self.assertEqual(r['locked_states'],{'PENDING':34});self.assertEqual(r['source_status_counts']['STATUS_FINAL'],9);self.assertEqual(r['new_outcome_games'],0)
 def test_missing_and_duplicate(self):
  self.assertEqual(states(LOCK,[],'2026-12-21T13:00:00Z')[0]['state'],'MISSING_EVENT')
  with self.assertRaisesRegex(ValueError,'Duplicate'):states(LOCK,[event(),event()],'2026-12-21T13:00:00Z')
 def test_identity_and_start_conflicts(self):
  e=event();e['competitions'][0]['competitors'][0]['id']='wrong'
  with self.assertRaisesRegex(ValueError,'Participant'):states(LOCK,[e],'2026-12-21T13:00:00Z')
  e=event();e['date']='2026-12-21T17:00:00Z'
  with self.assertRaisesRegex(ValueError,'Start'):states(LOCK,[e],'2026-12-21T13:00:00Z')
 def test_timezone_equivalence(self):
  e=event();e['date']='2026-12-21T10:00:00-06:00';self.assertEqual(states(LOCK,[e],'2026-12-21T13:00:00Z')[0]['state'],'PENDING')
 def test_final_requires_poststart_and_review(self):
  e=event();e['status']['type'].update(name='STATUS_FINAL',completed=True)
  with self.assertRaisesRegex(ValueError,'Final before'):states(LOCK,[e],'2026-12-21T13:00:00Z')
  self.assertEqual(states(LOCK,[e],'2026-12-22T00:00:00Z')[0]['state'],'FINAL_REQUIRES_REVIEW')
 def test_corruption_rejected(self):
  original=Path.read_bytes
  for name in ['run_receipt.json','sources.json','espn_bowls.json','cohort.csv']:
   def changed(p):return original(p)+(b'changed' if str(p)=='n21_originals/'+name else b'')
   with patch.object(Path,'read_bytes',changed):
    with self.assertRaises(ValueError):audit()
if __name__=='__main__':unittest.main()
