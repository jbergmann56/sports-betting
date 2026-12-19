import shutil,tempfile,unittest
from pathlib import Path
from paper_origin_audit import same,validate_pair,audit
class OriginTests(unittest.TestCase):
    def test_missing_values_preserved(self):
        self.assertTrue(same("",""))
        self.assertFalse(same("","0"))
        self.assertFalse(same("nan","nan"))
    def test_complementary_sides(self):
        r=[dict(side="Away",line="-4",p_win=".49",p_push=".02"),dict(side="Home",line="4",p_win=".49",p_push=".02")]
        validate_pair(r)
        with self.assertRaises(ValueError):validate_pair(r[:1])
        r[1]["p_push"]=".03"
        with self.assertRaises(ValueError):validate_pair(r)
    def test_original_links(self):
        r=audit(Path("origin"),Path("origin_capture"),Path("forecast"))
        self.assertEqual((r["paper_rows"],r["physical_games"]),(6,3))
        self.assertEqual(r["exact_forecast_value_matches"],42)
        self.assertEqual(r["prospective_admissions"],0)
    def test_changed_origin(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"origin";shutil.copytree("origin",p)
            (p/"features.csv").write_text("changed")
            with self.assertRaises(ValueError):audit(p,Path("origin_capture"),Path("forecast"))
    def test_changed_body(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"capture";shutil.copytree("origin_capture",p)
            (p/"0001_NCAAFB_coupon_prematch.body").write_text("changed")
            with self.assertRaises(ValueError):audit(Path("origin"),p,Path("forecast"))
if __name__=="__main__":unittest.main()
