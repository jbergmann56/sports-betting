import tempfile,shutil,unittest
from pathlib import Path
from dec19_packet_screen import screen

class PacketTests(unittest.TestCase):
    def test_original_allowlisted_screen(self):
        r=screen('newpacket',Path('origin/features.csv'))
        self.assertEqual((r['verified_files'],r['feature_rows'],r['board_rows']),(6,48,39))
        self.assertEqual(r['source_receipts_after_feature_cutoff'],4)
        self.assertEqual(r['feature_changes_against_dec15']['pfpa']['rows_changed_above_1e_10'],6)
        self.assertAlmostEqual(r['feature_changes_against_dec15']['pfpa']['max_absolute_change'],.8712121212121176)
        self.assertEqual(r['prospective_admissions'],0)
    def test_each_selected_input_corruption_rejected(self):
        for name in ['run_receipt.json','features.csv','cohort.csv','board_input.json','postseason.json','sources.json']:
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/'packet';shutil.copytree('newpacket',p)
                with (p/name).open('a') as f:f.write('changed')
                with self.assertRaisesRegex(ValueError,'hash mismatch'):screen(p,Path('origin/features.csv'))
    def test_changed_baseline_identity_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'baseline.csv'
            p.write_text(Path('origin/features.csv').read_text().replace('kennesawstate','wrong',1))
            with self.assertRaisesRegex(ValueError,'identity population'):screen('newpacket',p)
    def test_nonfinite_baseline_rejected(self):
        import pandas as pd
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'baseline.csv';f=pd.read_csv('origin/features.csv');f.loc[0,'z']=float('nan');f.to_csv(p,index=False)
            with self.assertRaisesRegex(ValueError,'Nonfinite'):screen('newpacket',p)

if __name__=='__main__':unittest.main()
