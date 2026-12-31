import unittest
from scripts.research.ncaafb_outcome_tier_sensitivity import summarize,evaluate
from scripts.research.ncaafb_frozen_paired_comparison import load_cohort

def row(i,key,p=.8,y=1,tier='stored_original_scores'):
    return dict(forecast_index0=str(i),game_key='2024|'+key,test_year='2024',archived_probability=str(p),market_no_vig_decisive='.5',repaired_outcome=str(y),outcome_tier=tier)

class TierSensitivityTests(unittest.TestCase):
    def test_equal_key_does_not_duplicate_forecast_weight(self):
        r=summarize([row(1,'a'),row(2,'a'),row(3,'b',.2)],10)
        self.assertAlmostEqual(r['equal_key']['model_brier'],.34)
        self.assertNotAlmostEqual(r['equal_record']['model_brier'],.34)
    def test_tiny_tier_interval_unavailable(self):
        r=summarize([row(1,'a')],10)
        self.assertIsNone(r['descriptive_brier_delta_95'])
    def test_seed_reproducibility_and_bootstrap_point(self):
        rows=[row(i,str(i),.2 if i%2 else .8) for i in range(30)]
        a=summarize(rows,100);b=summarize(rows,100)
        self.assertEqual(a,b)
        self.assertAlmostEqual(a['equal_key']['brier_delta_model_minus_market'],.09)
    def test_unknown_tier_rejected(self):
        with self.assertRaisesRegex(ValueError,'unexpected outcome tier'):
            evaluate([row(1,'a',tier='unknown')],10)
    def test_actual_partition_conservation_and_overlap(self):
        rows=load_cohort('docs/research/ncaafb/evidence/single_state_frozen_20261230_0300.csv')
        r=evaluate(rows,10)
        self.assertEqual(sum(r['tier_records'].values()),1075)
        self.assertEqual(r['original_keys'],963)
        self.assertEqual(r['tier_key_sum'],964)
        self.assertEqual(r['keys_in_multiple_tiers'],1)
        self.assertEqual(r['original_other_shared_keys'],0)

if __name__=='__main__':unittest.main()
