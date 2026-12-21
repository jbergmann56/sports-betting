import unittest
from pathlib import Path
from unittest.mock import patch
from p7_source_recovery import audit,representations,digest,population
class SourceRecoveryTests(unittest.TestCase):
 def test_line_ending_identity_is_explicit(self):
  r=representations(b'a\nb\n',digest(b'a\r\nb\r\n'));self.assertFalse(r['retrieved_matches']);self.assertTrue(r['crlf_representation_matches'])
 def test_other_changes_are_not_accepted(self):
  self.assertFalse(representations(b'a changed\nb\n',digest(b'a\r\nb\r\n'))['crlf_representation_matches'])
 def test_population_requires_exact_market_keys(self):
  r=[dict(year='2023',event='one',market=m) for m in ['Moneyline','Spread','Total']];self.assertEqual(population(r),{2023:{'one'}})
  for x in [r[:2],r+[r[0]]]:
   with self.assertRaises(ValueError):population(x)
 def test_original_fold_and_source_binding(self):
  r=audit();self.assertEqual(len(r['historical_inputs']),12);self.assertEqual([v['authenticated_prior_event_count'] for v in r['folds'].values()],[415,858,1306]);self.assertFalse(r['exact_p6_runtime_bytes_resolved'])
  for n in ['ncaafb_p7.py','ncaafb_p7_forward.py','ncaafb_p7_prices.py','ncaafb_p6_inputs.json']:self.assertTrue(r['source_representations'][n]['crlf_representation_matches'])
 def test_changed_input_rejected(self):
  original=Path.read_bytes
  def changed(p):return original(p)+(b'changed' if str(p)=='historical_inputs/schedule_2023.csv' else b'')
  with patch.object(Path,'read_bytes',changed):
   with self.assertRaisesRegex(ValueError,'Historical input hash'):audit()
 def test_changed_p7_source_rejected(self):
  original=Path.read_bytes
  def changed(p):return original(p)+(b'changed' if str(p)=='recovered_code/ncaafb_p7.py' else b'')
  with patch.object(Path,'read_bytes',changed):
   with self.assertRaisesRegex(ValueError,'P7 source representation'):audit()
if __name__=='__main__':unittest.main()
