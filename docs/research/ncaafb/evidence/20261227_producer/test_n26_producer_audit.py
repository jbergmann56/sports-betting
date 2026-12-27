import unittest
from n26_producer_audit import digest,clock,archive_index,bind
class ProducerTests(unittest.TestCase):
 def test_byte_binding(self):
  b=b'original';ix=archive_index({'files':[{'path':'x','bytes':len(b),'sha256':digest(b)}]});self.assertTrue(bind(ix,'x',b))
 def test_hash_change_rejected(self):
  ix={'x':{'bytes':3,'sha256':digest(b'abc')}}
  with self.assertRaises(ValueError):bind(ix,'x',b'abd')
 def test_size_change_rejected(self):
  ix={'x':{'bytes':4,'sha256':digest(b'abc')}}
  with self.assertRaises(ValueError):bind(ix,'x',b'abc')
 def test_duplicate_paths_rejected(self):
  with self.assertRaises(ValueError):archive_index({'files':[{'path':'x'},{'path':'x'}]})
 def test_timezone_required_and_offsets_equal(self):
  with self.assertRaises(ValueError):clock('2026-12-26T06:31:00')
  self.assertEqual(clock('2026-12-26T00:31:00-06:00'),clock('2026-12-26T06:31:00Z'))
if __name__=='__main__':unittest.main()
