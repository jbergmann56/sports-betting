import unittest
from n25h_source_audit import changed_start,projection_equal
class SourceAuditTests(unittest.TestCase):
 def test_equivalent_offsets_not_change(self):self.assertEqual(changed_start('2026-11-14T14:30:00-06:00','2026-11-14T20:30:00Z'),(False,False))
 def test_date_change_flagged(self):self.assertEqual(changed_start('2026-11-14T15:15:00-06:00','2026-11-15T18:00:00Z'),(True,True))
 def test_naive_time_rejected(self):
  with self.assertRaises(ValueError):changed_start('2026-11-14T14:30:00','2026-11-14T20:30:00Z')
 def test_projection_preserves_original_fields(self):
  self.assertTrue(projection_equal({'status':'Unscored','odds':''},{'status':'Unscored','odds':'','utc':'known'}));self.assertFalse(projection_equal({'odds':''},{'odds':'100'}))
 def test_missing_field_rejected(self):
  with self.assertRaises(ValueError):projection_equal({'status':'Unscored'},{})
if __name__=='__main__':unittest.main()
