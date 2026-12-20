import shutil,tempfile,unittest
from pathlib import Path
from dec19_feature_drift import audit,EXTRA
ARCHIVE=Path('inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip')
class DriftTests(unittest.TestCase):
    def test_four_game_attribution_and_replay(self):
        r=audit(ARCHIVE,'newpacket','origin')
        self.assertEqual((r['original_schedule_rows'],r['new_schedule_rows'],r['target_rows']),(819,823,48))
        self.assertEqual((r['new_feature_receipt']['rows'],r['deletion_feature_rows']),(435,431))
        self.assertEqual(len(r['added_games']),4)
        self.assertEqual(r['retained_nonclock_changes'],{})
        self.assertLess(max(r['new_target_feature_errors'].values()),1e-10)
        self.assertLess(max(r['four_game_deletion_errors_vs_dec15'].values()),1e-10)
        self.assertEqual(r['prospective_admissions'],0)
    def test_each_lineage_input_corruption_rejected(self):
        for name in EXTRA:
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/'packet';shutil.copytree('newpacket',p)
                with (p/name).open('a') as f:f.write('changed')
                with self.assertRaisesRegex(ValueError,'hash mismatch'):audit(ARCHIVE,p,'origin')
if __name__=='__main__':unittest.main()
