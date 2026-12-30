import unittest
from scripts.research.ncaafb_forecast_identity import audit

def row(**kw):
    return dict(dict(test_year='2024',game_key='2024|8|Away|Home',side='Away',
        **{'Team line':'3.5','SRS_diff':'1','Spread Diff':'2','prob':'.55'}),**kw)

class IdentityTests(unittest.TestCase):
    def test_exact_duplicates_do_not_inflate(self):
        r=audit([row(),row()]);self.assertEqual(r['exact_duplicate_rows'],1)
        self.assertEqual(r['eligible_distinct_rows'],1)
    def test_quote_and_side_variants_are_separate(self):
        r=audit([row(),row(**{'Team line':'4','prob':'.6'}),row(side='Home',prob='.45')])
        self.assertEqual(r['visible_input_cells'],3);self.assertEqual(r['varying_probability_cells'],0)
    def test_identical_visible_inputs_with_different_p_are_exposed(self):
        r=audit([row(),row(prob='.65')]);self.assertEqual(r['varying_probability_cells'],1)
        self.assertAlmostEqual(r['max_probability_span'],.1)
    def test_missing_probability_is_excluded_not_filled(self):
        r=audit([row(prob=''),row(prob='nan'),row(prob='1.1'),row()])
        self.assertEqual(r['excluded_distinct_rows'],3);self.assertEqual(r['eligible_distinct_rows'],1)

if __name__=='__main__':unittest.main()
