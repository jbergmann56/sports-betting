import copy,csv,json,shutil,tempfile,unittest
from pathlib import Path
from manual_export_audit import *
P=Path('later/Sports-Betting')
class ManualTests(unittest.TestCase):
 def test_original_coverage_and_parity(self):
  r=audit(P);self.assertEqual((r['rows'],r['safe_fields_compared'],r['populated_win_rows'],r['missing_win_rows']),(400,7600,81,319))
  self.assertEqual(r['condition_games'],{'Listed':35,'If played':5});self.assertEqual(r['scored_condition_rows'],{'Listed':71,'If played':10})
  self.assertEqual(r['explicit_time_identity_fields_present'],[])
 def test_changed_public_field_rejected(self):
  rs=json.loads((P/'NCAAFB_Betsheet_2026-12-19.json').read_text())['rows'];cs=[dict(x) for x in rs];cs[0]['odds']=999
  with self.assertRaises(ValueError):compare(cs,rs)
 def test_private_fields_excluded(self):
  rs=json.loads((P/'NCAAFB_Betsheet_2026-12-19.json').read_text())['rows'];cs=copy.deepcopy(rs)
  for x in cs:
   for k in ['cash_pnl','cash_bets','cash_per_bet','bet_status']:x[k]='PRIVATE_TEST_DO_NOT_READ'
  self.assertEqual(compare(cs,rs),7600)
 def test_corrupted_originals_rejected(self):
  for n in SHAS:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d);shutil.copy(P/n,p/n)
    for other in SHAS:
     if other!=n:shutil.copy(P/other,p/other)
    with (p/n).open('a') as f:f.write('changed')
    with self.assertRaisesRegex(ValueError,'hash mismatch'):audit(p)
 def test_nonfinite_or_missing_public_field_rejected(self):
  rs=json.loads((P/'NCAAFB_Betsheet_2026-12-19.json').read_text())['rows']
  for v in ['nan','inf',None]:
   cs=copy.deepcopy(rs);cs[0]['odds']=v
   with self.assertRaises(ValueError):compare(cs,rs)
if __name__=='__main__':unittest.main()
