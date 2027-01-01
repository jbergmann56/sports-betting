import tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import openpyxl
from scripts.research.ncaafb_ml_workbook_receipts import run,inspect,archive_info,PATH
class WorkbookReceiptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=run()
    def test_zip_inventory_and_no_invented_core_timestamp(self):
        r=self.r
        self.assertEqual(len(r['sheets']),6);self.assertEqual(sum(s['nonblank_cells'] for s in r['sheets']),303)
        self.assertFalse(r['archive']['core_properties_present']);self.assertIsNone(r['archive']['stored_core_created'])
        with ZipFile(PATH) as z:self.assertNotIn('docProps/core.xml',z.namelist())
        self.assertEqual(r['archive']['formula_elements'],0);self.assertEqual(r['membership_header_markers'],[])
    def test_original_summary_counts_reconcile_without_scoring(self):
        r=self.r;self.assertTrue(all(r['summary_arithmetic_checks'].values()))
        a,b=r['pooled_counts_claims'];y=next(x for x in r['tier_counts_claims'] if x['season']==2023)
        self.assertEqual((a['n']-b['n'],a['wins']-b['wins']),(y['tier_a_n'],y['tier_a_wins']))
        self.assertEqual((y['tier_a_n'],y['tier_a_wins'],y['provenance_label']),(13,3,'Reconstructed'))
    def test_changed_summary_and_added_membership_marker_detected(self):
        w=openpyxl.load_workbook(PATH);w['Pooled Summary']['B2']=999
        w.create_sheet('Training records')['A1']='Source Game ID';r=inspect(w);w.close()
        self.assertFalse(r['summary_arithmetic_checks']['pooled_n_matches'])
        self.assertEqual(r['membership_header_markers'][0]['marker'],'sourcegameid')
    def test_hash_rejection_and_private_cell_not_exported(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.xlsx';p.write_bytes(Path(PATH).read_bytes()+b'x')
            with self.assertRaisesRegex(ValueError,'hash'):run(p)
        w=openpyxl.load_workbook(PATH);w['Recent Robustness']['Z50']='PRIVATE_CONTROL'
        self.assertNotIn('PRIVATE_CONTROL',str(inspect(w)));w.close()
    def test_referenced_master_missing_ml_is_explicit(self):
        gap=self.r['reference_master_gap'];self.assertEqual(gap['rows'],910)
        self.assertTrue(all(v==0 for v in gap['nonblank'].values()))
        self.assertFalse(self.r['execution_verified']);self.assertFalse(self.r['independent_pregame_timing_verified'])
if __name__=='__main__':unittest.main()
