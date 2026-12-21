import json,shutil,tempfile,unittest
from pathlib import Path
from manual_related_lineage import *
from normalization_candidate import diagnose
R=Path('related/Sports-Betting');M=Path('later/Sports-Betting');O=Path('originals/dec15_features.csv');A=Path('inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip')
class RelatedTests(unittest.TestCase):
 def test_original_formats_and_feature_lineage(self):
  r=audit(R,M,O);self.assertEqual((r['html_rows'],r['xlsx_rows'],r['html_safe_cells_compared'],r['xlsx_safe_cells_compared']),(400,400,7600,9200))
  self.assertEqual((r['joined_matchup_labels'],r['listed_labels'],r['if_played_labels'],r['z_disagreements_above_1e_10']),(40,35,5,40))
  self.assertLess(r['max_slope_error'],1e-10);self.assertEqual(r['max_pfpa_error'],0)
 def test_rank_and_whitespace_normalization(self):
  self.assertEqual(normalize('  Iowa  (#11) @ Tennessee (#6)  '),'Iowa @ Tennessee')
  self.assertNotEqual(normalize('Iowa State @ Tennessee'),'Iowa @ Tennessee')
 def test_ambiguous_normalized_label_rejected(self):
  with self.assertRaises(ValueError):unique_label([{'matchup':'Iowa (#11) @ Tennessee'},{'matchup':'Iowa @ Tennessee'}],'matchup')
 def test_changed_value_rejected(self):
  equal(1.,1.+1e-12,'z')
  with self.assertRaises(ValueError):equal(1.,1.001,'z')
 def test_related_source_corruption(self):
  for name in ['NCAAFB_Betsheet_2026-12-19.html','NCAAFB_Betsheet_2026-12-19.xlsx']:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    for n in [name,'NCAAFB_Betsheet_2026-12-19.xlsx' if name.endswith('.html') else 'NCAAFB_Betsheet_2026-12-19.html']:shutil.copy(R/n,p/n)
    with (p/name).open('ab') as f:f.write(b'changed')
    with self.assertRaisesRegex(ValueError,'Original hash mismatch'):audit(p,M,O)
 def test_predefined423_candidate_not_certified(self):
  r=audit(R,M,O);c=diagnose(A,'originals/model_input.csv','originals/run_receipt.json',r)
  self.assertEqual((c['original_feature_rows'],c['candidate_feature_rows']),(431,423))
  self.assertFalse(c['candidate_matches_at_1e_10']);self.assertGreater(c['absolute_candidate_sd_error'],.02)
if __name__=='__main__':unittest.main()
