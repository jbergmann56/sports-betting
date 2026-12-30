import unittest,tempfile
from pathlib import Path
from scripts.research.ncaafb_frozen_paired_comparison import evaluate,load_cohort
def row(i,key='2024|8|A|H',p='.8',q='.5',y='1'):return dict(forecast_index0=str(i),game_key=key,test_year='2024',archived_probability=p,market_no_vig_decisive=q,repaired_outcome=y)
class PairedTests(unittest.TestCase):
    def test_known_binary_errors(self):
        r=evaluate([row(0)],20)['equal_key'];self.assertAlmostEqual(r['model_brier'],.04);self.assertAlmostEqual(r['brier_delta_model_minus_market'],-.21)
        self.assertAlmostEqual(r['model_logloss'],.2231435513142097)
    def test_record_and_key_weighting_differ(self):
        r=evaluate([row(0),row(1),row(2,key='2024|9|B|H',p='.2')],20);self.assertAlmostEqual(r['equal_key']['model_brier'],.34);self.assertAlmostEqual(r['equal_record']['model_brier'],.24)
    def test_losses_are_averaged_not_probabilities(self):
        r=evaluate([row(0,p='.9'),row(1,p='.1')],20);self.assertAlmostEqual(r['equal_key']['model_brier'],.41)
    def test_identical_forecasts_have_zero_paired_intervals(self):
        r=evaluate([row(0,p='.5')],20);self.assertEqual(r['equal_key']['descriptive_brier_delta_95'],[0,0]);self.assertEqual(r['equal_record']['descriptive_logloss_delta_95'],[0,0])
    def test_tampered_cohort_and_nonbinary_outcome_fail(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.csv';p.write_text('changed')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):load_cohort(p)
        with self.assertRaisesRegex(ValueError,'invalid frozen'):evaluate([row(0,y='.5')],20)
if __name__=='__main__':unittest.main()
