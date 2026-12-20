import shutil
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from dec15_feature_parity import audit, compare

ARCHIVE = Path('inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip')

def frame():
    return pd.DataFrame([dict(game_id=1, week=16, a='a', h='b',
        slope_diff=.1, pfpa=50., z=.05), dict(game_id=2, week=16,
        a='c', h='d', slope_diff=-.1, pfpa=55., z=-.05)])

class FeatureParityTests(unittest.TestCase):
    def test_all_original_targets_and_receipt(self):
        r = audit(ARCHIVE, Path('origin'))
        self.assertEqual((r['schedule_rows'],r['target_rows'],r['compared_numeric_cells']), (819,48,144))
        self.assertEqual(sum(r['feature_rows_by_week'].values()),431)
        self.assertTrue(r['strict_timing_mode_rejected'])
        self.assertLess(max(r['maximum_absolute_error'].values()),1e-10)
        self.assertEqual(r['prospective_admissions'],0)

    def test_comparison_tolerates_order_and_roundoff(self):
        f = frame(); g = f.iloc[::-1].copy(); g['pfpa'] += 1e-12
        self.assertLess(compare(f,g)['pfpa'],1e-10)

    def test_missing_and_duplicate_ids_rejected(self):
        f = frame()
        for g in [f.iloc[:1],pd.concat([f,f.iloc[:1]])]:
            with self.assertRaises(ValueError): compare(f,g)

    def test_identity_and_value_corruption_rejected(self):
        f = frame()
        for col,val in [('h','wrong'),('week',15),('pfpa',51.),('z',float('nan'))]:
            g=f.copy();g.loc[0,col]=val
            with self.assertRaises(ValueError):compare(f,g)

    def test_original_input_and_receipt_corruption_rejected(self):
        for name in ['features.csv','model_compatibility_schedule.csv','run_receipt.json']:
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/'origin';shutil.copytree('origin',p)
                with (p/name).open('a') as f: f.write('changed')
                with self.assertRaisesRegex(ValueError,'input SHA mismatch'):audit(ARCHIVE,p)

    def test_wrong_archive_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'wrong.zip';p.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError,'Archive SHA mismatch'):audit(p,Path('origin'))

if __name__=='__main__':unittest.main()
