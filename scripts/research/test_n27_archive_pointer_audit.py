import unittest
from n27_archive_pointer_audit import availability,safe_legacy,checked
class PointerTests(unittest.TestCase):
 def test_missing_feature_fields_are_not_inferred(self):
  r=availability([dict(year='2023',week='8',event='a',p_win='.5')])
  self.assertFalse(r['required_tuple_fields_present']);self.assertIn('strength',r['missing_tuple_fields'])
 def test_market_copies_do_not_triple_event_coverage(self):
  self.assertEqual(availability([dict(year='2023',event='a')]*3)['year2023_unique_ids'],1)
 def test_later_year_features_do_not_cover_2023(self):
  r=availability([dict(year='2024',week='8',event='a',strength='1',points='50',margin='7',total='47')])
  self.assertTrue(r['required_tuple_fields_present']);self.assertEqual(r['year2023_rows'],0)
 def test_legacy_projection_omits_private_values_and_preserves_ids(self):
  r=safe_legacy([{'year':'2023','Source Game ID':'001','private_value':'do not retain'}],{'1'})
  self.assertEqual(r['exact_source_id_overlap'],0);self.assertNotIn('do not retain',str(r))
 def test_hash_corruption_rejected(self):
  with self.assertRaises(ValueError):checked(b'changed','0'*64)
if __name__=='__main__':unittest.main()
