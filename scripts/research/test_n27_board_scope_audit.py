import copy,unittest
from n27_board_scope_audit import scope
class BoardScopeTests(unittest.TestCase):
 def setUp(self):
  self.b=[dict(reference_id='b1',away='A',home='B',tip='2026-12-21 10:00 CT',source='archived-source')]
  self.c=[dict(reference_id='b1',event_id='b1',espn_id='e1',matchup='A @ B',listing='LISTED',matchup_status='CONFIRMED')]
 def test_exact_scope_keeps_timing_unverified(self):
  r=scope(self.b,self.c,{'e1'});self.assertEqual(r['frozen_ids_present'],1);self.assertFalse(r['manual_intake_verified']);self.assertEqual(r['row_capture_fields'],[])
 def test_extra_and_missing_do_not_expand_frozen_cohort(self):
  r=scope(self.b,self.c,{'frozen'});self.assertEqual(r['missing_frozen_ids'],['frozen']);self.assertEqual(r['extra_games'][0]['espn_id'],'e1');self.assertEqual(r['new_forecasts_adopted'],0)
 def test_duplicate_and_missing_board_reference_rejected(self):
  for b,c in [(self.b*2,self.c),(self.b,self.c*2),([],self.c)]:
   with self.assertRaises(ValueError):scope(b,c,{'e1'})
 def test_name_missing_id_rejected_and_reference_conflict_explicit(self):
  for key,value in [('matchup','B @ A'),('espn_id','')]:
   c=copy.deepcopy(self.c);c[0][key]=value
   with self.assertRaises(ValueError):scope(self.b,c,{'e1'})
  c=copy.deepcopy(self.c);c[0]['event_id']='other'
  r=scope(self.b,c,{'e1'});self.assertEqual(r['reference_event_matches'],0);self.assertEqual(len(r['reference_event_conflicts']),1);self.assertEqual(r['new_forecasts_adopted'],0)
if __name__=='__main__':unittest.main()
