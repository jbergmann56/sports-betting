import unittest
from copy import deepcopy
from scripts.research.ncaafb_year_provenance import cell,evaluate
from scripts.research.ncaafb_frozen_paired_comparison import load_cohort

class YearProvenanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=load_cohort('docs/research/ncaafb/evidence/single_state_frozen_20261230_0300.csv')
    def test_empty_cell_is_not_zero_error(self):
        r=cell([]);self.assertIsNone(r['equal_key']);self.assertEqual(r['original_keys'],0);self.assertIsNone(r['descriptive_brier_delta_95'])
    def test_two_key_cell_has_no_interval(self):
        rows=[r for r in self.rows if r['test_year']=='2021' and r['outcome_tier']!='stored_original_scores']
        r=cell(rows);self.assertEqual(r['original_keys'],2);self.assertIsNone(r['descriptive_logloss_delta_95'])
    def test_all_years_and_conservation(self):
        r=evaluate(self.rows,10)
        self.assertEqual(list(r['years']),['2021','2022','2024'])
        self.assertEqual(sum(y['records'] for y in r['years'].values()),1075)
        self.assertEqual(sum(y['keys'] for y in r['years'].values()),963)
        self.assertEqual(r['years']['2022']['other_sources']['interval_status'],'UNAVAILABLE_EMPTY_CELL')
    def test_aggregate_group_point_reconciliation(self):
        r=evaluate(self.rows,10)['reconstructed_aggregate_group_deltas']
        self.assertAlmostEqual(r['stored_original']['brier_delta_model_minus_market'],.0034373675823297645,places=12)
        self.assertAlmostEqual(r['other_sources']['brier_delta_model_minus_market'],-.005004055261777357,places=12)
    def test_cross_group_key_rejected(self):
        rows=deepcopy(self.rows);seen={}
        for row in rows:
            if row['game_key'] in seen:
                row['outcome_tier']='stored_original_scores' if seen[row['game_key']]!='stored_original_scores' else 'saved_event_pool'
                break
            seen[row['game_key']]=row['outcome_tier']
        with self.assertRaisesRegex(ValueError,'key crosses provenance groups'):evaluate(rows,10)

if __name__=='__main__':unittest.main()
