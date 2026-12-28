import unittest,copy
from n27_initial_source_audit import bind_table,checked
class InitialTests(unittest.TestCase):
 def setUp(self):
  self.roster={str(i):{'matchup':str(i)} for i in range(34)}
  self.rows=[dict(espn_id=str(i),matchup=str(i),state='PENDING',evidence='run') for i in range(34)]
 def test_sparse_table_does_not_supply_start_participant_fields(self):
  r=bind_table(self.rows,self.roster,'PENDING','run')
  self.assertEqual(r['matched_ids'],34);self.assertFalse(r['participant_start_columns_present'])
 def test_missing_or_duplicate_ids_rejected(self):
  with self.assertRaises(ValueError):bind_table(self.rows[:-1],self.roster,'PENDING')
  with self.assertRaises(ValueError):bind_table(self.rows+[self.rows[0]],self.roster,'PENDING')
 def test_wrong_name_state_or_pointer_rejected(self):
  for key,value in [('matchup','other'),('state','FINAL'),('evidence','other')]:
   rows=copy.deepcopy(self.rows);rows[0][key]=value
   with self.assertRaises(ValueError):bind_table(rows,self.roster,'PENDING','run')
if __name__=='__main__':unittest.main()
