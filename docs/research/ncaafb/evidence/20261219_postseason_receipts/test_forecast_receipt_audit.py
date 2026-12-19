import shutil,tempfile,unittest
from pathlib import Path
from forecast_receipt_audit import american,vector,audit
class ReceiptTests(unittest.TestCase):
    def test_even_price(self):
        self.assertEqual(american("EVEN"),100)
        self.assertEqual(american("-110"),-110)
        for x in ["nan","0","50"]:
            with self.assertRaises(ValueError):american(x)
    def test_probability_vector(self):
        self.assertEqual(vector(dict(p_win=".4",p_push=".1",p_loss=".5")),[.4,.1,.5])
        with self.assertRaises(ValueError):vector(dict(p_win=".5",p_push="nan",p_loss=".5"))
    def test_original_coverage(self):
        r=audit(Path("forecast"),Path("capture"))
        self.assertEqual((r["rows"],r["offered_rows"],r["supported_games"]),(420,418,35))
        self.assertEqual(len(r["supported_rows"]),71)
        self.assertEqual((r["paper_rows"],r["paper_games"]),(6,3))
        self.assertEqual(r["prospective_admissions"],0)
    def test_changed_forecast(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"forecast";shutil.copytree("forecast",root)
            (root/"features.csv").write_text("changed")
            with self.assertRaises(ValueError):audit(root,Path("capture"))
    def test_changed_raw_capture(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"capture";shutil.copytree("capture",root)
            (root/"0001_NCAAFB_coupon_prematch.body").write_text("changed")
            with self.assertRaises(ValueError):audit(Path("forecast"),root)
if __name__=="__main__":unittest.main()
