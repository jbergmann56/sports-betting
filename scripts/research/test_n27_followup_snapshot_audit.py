import unittest,copy
from n27_followup_snapshot_audit import compare
class FollowupTests(unittest.TestCase):
 def setUp(self):
  self.r=[dict(espn_id='a',away_id='1',home_id='2',start_utc='2026-12-21T16:00Z')]
  self.e=[dict(id='a',date='2026-12-21T16:00Z',status=dict(type=dict(completed=False)),competitions=[dict(date='2026-12-21T16:00Z',startDate='2026-12-21T16:00Z',competitors=[dict(homeAway=k,team=dict(id=i)) for k,i in [('away','1'),('home','2')]])])]
 def test_unchanged_comparison(self):
  r=compare(self.r,self.e,self.e);self.assertEqual(r['unchanged_roster_records'],1);self.assertEqual(r['later_roster_finals'],0)
 def test_duplicate_and_missing_identity_rejected(self):
  for rows,events in [(self.r*2,self.e),(self.r,[])]:
   with self.assertRaises(ValueError):compare(rows,self.e,events)
 def test_participant_conflict_rejected_and_all_start_fields_preserved(self):
  e=copy.deepcopy(self.e);e[0]['competitions'][0]['competitors'][0]['team']['id']='9'
  with self.assertRaises(ValueError):compare(self.r,self.e,e)
  e=copy.deepcopy(self.e);e[0]['date']='2026-12-21T16:10Z';e[0]['competitions'][0].update(date=e[0]['date'],startDate=e[0]['date'])
  r=compare(self.r,self.e,e);self.assertEqual(len(r['checks'][0]['later']['start_changes']),3);self.assertEqual(r['later_roster_start_matches'],0)
 def test_outside_final_excluded_from_roster(self):
  e=copy.deepcopy(self.e);other=copy.deepcopy(e[0]);other['id']='outside';other['status']['type']['completed']=True;e.append(other)
  r=compare(self.r,self.e,e);self.assertEqual(r['new_outside_roster_finals'],['outside']);self.assertEqual(r['later_roster_finals'],0)
if __name__=='__main__':unittest.main()
