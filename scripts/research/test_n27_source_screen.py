import copy,unittest
from n27_source_screen import event_check,index,clock,check
class SourceTests(unittest.TestCase):
 def setUp(self):
  self.r=dict(away_id='1',home_id='2',start_utc='2026-12-22T01:30:00Z')
  self.e=dict(date=self.r['start_utc'],competitions=[dict(date=self.r['start_utc'],competitors=[dict(homeAway='away',team={'id':'1'},score='10'),dict(homeAway='home',team={'id':'2'},score='20')])],status={'type':dict(completed=True,state='post',name='STATUS_FINAL')})
 def test_score_and_identity(self):
  self.assertEqual(event_check(self.r,self.e)['scores'],[10,20])
  self.e['competitions'][0]['competitors'][0]['team']['id']='wrong'
  with self.assertRaises(ValueError):event_check(self.r,self.e)
 def test_start_change_preserved(self):
  self.e['date']='2026-12-22T01:40:00Z'
  self.assertIn('event_date',event_check(self.r,self.e)['start_changes'])
 def test_final_state_and_score_rejected(self):
  self.e['status']['type']['state']='in'
  with self.assertRaises(ValueError):event_check(self.r,self.e)
 def test_duplicate_event_rejected(self):
  with self.assertRaises(ValueError):index([{'id':'a'},{'id':'a'}],'id')
 def test_clock_and_byte_corruption(self):
  with self.assertRaises(ValueError):clock('2026-12-22T01:30:00')
  with self.assertRaises(ValueError):check(b'changed','0'*64)
if __name__=='__main__':unittest.main()
