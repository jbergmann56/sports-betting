import unittest
import numpy as np
from scripts.research.ncaafb_week_block_sensitivity import evaluate,build_blocks,sample_means
def row(i,key,p='.8',q='.5'):return dict(forecast_index0=str(i),game_key=key,test_year=key.split('|')[0],archived_probability=p,market_no_vig_decisive=q,repaired_outcome='1')
class WeekBlockTests(unittest.TestCase):
    def test_denominator_uses_all_sampled_keys(self):
        a=sample_means(np.array([[2.,4.],[12.,16.]]),np.array([1,4]),np.array([[0,1],[1,1]]))
        np.testing.assert_allclose(a,[[2.8,4],[3,4]])
    def test_original_year_key_shares_are_fixed(self):
        r=evaluate([row(0,'2021|8|A|H'),row(1,'2024|8|B|H',p='.2'),row(2,'2024|8|C|H',p='.2'),row(3,'2024|8|D|H',p='.2')],30)
        self.assertEqual(r['year_blocks']['2021']['fixed_key_share'],.25);self.assertAlmostEqual(r['brier_delta_model_minus_market'],.24)
    def test_one_week_block_keeps_all_keys_together(self):
        r=evaluate([row(0,'2024|8|A|H'),row(1,'2024|8|B|H',p='.2')],30)
        np.testing.assert_allclose(r['descriptive_week_block_brier_delta_95'],[.09,.09])
    def test_original_postseason_labels_are_preserved(self):
        y,n=build_blocks([row(0,'2024|90|A|H'),row(1,'2024|8|B|H')]);self.assertEqual(set(y['2024']['labels']),{'90','8'})
    def test_identical_model_market_has_zero_interval(self):
        r=evaluate([row(0,'2024|8|A|H',p='.5'),row(1,'2024|9|B|H',p='.5')],30)
        self.assertEqual(r['descriptive_week_block_brier_delta_95'],[0,0]);self.assertEqual(r['descriptive_week_block_logloss_delta_95'],[0,0])
if __name__=='__main__':unittest.main()
