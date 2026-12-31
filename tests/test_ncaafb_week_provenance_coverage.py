import unittest
from copy import deepcopy
from scripts.research.ncaafb_week_provenance_coverage import inventory
from scripts.research.ncaafb_frozen_paired_comparison import load_cohort

class WeekCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=load_cohort('docs/research/ncaafb/evidence/single_state_frozen_20261230_0300.csv')
    def test_zero_overlap_and_population_conservation(self):
        r=inventory(self.rows);self.assertEqual(r['common_weeks'],[])
        self.assertEqual((r['records'],r['original_keys']),(386,358))
        self.assertEqual(sum(v[k]['records'] for v in r['weeks'].values() for k in v),386)
        self.assertEqual(r['preperformance_common_week_weights'],{})
    def test_all_unmatched_weeks_preserved(self):
        r=inventory(self.rows)
        self.assertEqual(r['original_only_weeks'],['10','11','12'])
        self.assertEqual(r['other_only_weeks'],['13','14','15','90','91','92'])
    def test_duplicate_forecast_rejected(self):
        rows=[r for r in self.rows if r['test_year']=='2024']
        with self.assertRaisesRegex(ValueError,'duplicate forecast index'):inventory(rows+[rows[0]])
    def test_inconsistent_provenance_for_repeated_key_rejected(self):
        rows=deepcopy([r for r in self.rows if r['test_year']=='2024']);seen=set()
        for r in rows:
            if r['game_key'] in seen:
                r['outcome_tier']='stored_original_scores' if r['outcome_tier']!='stored_original_scores' else 'saved_event_pool';break
            seen.add(r['game_key'])
        with self.assertRaisesRegex(ValueError,'inconsistent key placement'):inventory(rows)
    def test_coverage_does_not_use_probability_or_outcome(self):
        rows=deepcopy(self.rows)
        for r in rows:r['archived_probability']=None;r['market_no_vig_decisive']=None;r['repaired_outcome']=None
        self.assertEqual(inventory(rows),inventory(self.rows))

if __name__=='__main__':unittest.main()
