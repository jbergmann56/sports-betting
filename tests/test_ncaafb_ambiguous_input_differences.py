import unittest
from scripts.research.ncaafb_ambiguous_input_differences import compare
def row(**kw):return dict(dict(Date='',Time='',**{'Away Line':'3','Away Line Odds':'-110','Home Line Odds':'-110','Away Odds':'150','Home Odds':'-170','Away SRS':'1','Home SRS':'2','Spread Diff':'-2','Away Slope':'1','Home Slope':'0'}),**kw)
class DifferenceTests(unittest.TestCase):
    def test_common_srs_offset_preserves_declared_differences(self):
        r=compare([row(),row(**{'Away SRS':'4','Home SRS':'5'})]);self.assertTrue(r['declared_difference_tuple_equivalent'])
    def test_sentinel_transition_is_not_equivalent(self):
        r=compare([row(**{'Away SRS':'-30','Home SRS':'-29'}),row()]);self.assertFalse(r['declared_difference_tuple_equivalent'])
    def test_changed_slope_difference_remains_distinct(self):
        self.assertFalse(compare([row(),row(**{'Home Slope':'3'})])['declared_difference_tuple_equivalent'])
    def test_moneyline_change_does_not_change_spread_price(self):
        r=compare([row(),row(**{'Away Odds':'160'})]);self.assertTrue(r['spread_prices_same']);self.assertFalse(r['moneyline_prices_same'])
    def test_dates_never_establish_independent_capture(self):
        r=compare([row(Date='11/1/2024'),row()]);self.assertFalse(r['independent_capture_time_established']);self.assertFalse(r['all_date_time_blank'])
if __name__=='__main__':unittest.main()
