import unittest
from scripts.research.ncaafb_late_input_coverage import account

def forecast(**kw):return dict(dict(test_year='2024',game_key='2024|13|A|H',side='Away',**{'Team line':'3','SRS_diff':'-1','Spread Diff':'-2','prob':'.55'}),**kw)
def source(**kw):return dict(dict(year='2024',week='13',Away='A',Home='H',**{'Away Line':'3','Away SRS':'1','Home SRS':'2','Spread Diff':'-2','Away Slope':'1','Home Slope':'0'}),**kw)
class CoverageTests(unittest.TestCase):
    def test_duplicate_observations_are_not_extra_states_or_forecasts(self):
        s,r=account([forecast(),forecast()],[source(),source()]);self.assertEqual(s['distinct_complete_forecasts'],1)
        self.assertEqual(s['one_state_multiple_source_rows'],1);self.assertEqual(s['executed_runtime_bindings_certified'],0)
    def test_different_slopes_remain_ambiguous(self):
        s,r=account([forecast()],[source(),source(**{'Home Slope':'2'})]);self.assertEqual(r[0]['status'],'MULTIPLE_STORED_STATES')
    def test_missing_source_is_not_filled(self):
        s,r=account([forecast()],[]);self.assertEqual(r[0]['status'],'NO_SOURCE_MATCH');self.assertEqual(r[0]['archived_probability'],'.55')
    def test_srs_offsets_are_distinct_even_with_equal_difference(self):
        s,r=account([forecast()],[source(),source(**{'Away SRS':'-30','Home SRS':'-29'})]);self.assertEqual(r[0]['stored_state_count'],2)
    def test_year_conflict_is_invalid(self):
        s,r=account([forecast(test_year='2025')],[source()]);self.assertEqual(r[0]['status'],'INVALID_FORECAST')
if __name__=='__main__':unittest.main()
