import csv,io,json,tempfile,unittest
from pathlib import Path
from calibration_uncertainty import audit,poisson_binomial,wilson
class CalibrationTests(unittest.TestCase):
    def test_binomial_reference(self):
        r=poisson_binomial([.5,.5],0)
        self.assertAlmostEqual(r['lower_tail'],.25)
        self.assertAlmostEqual(r['sd'],(0.5)**.5)
        self.assertEqual(r['central95_count'],[0,2])
    def test_deterministic_outcomes(self):
        r=poisson_binomial([0,1],1)
        self.assertEqual((r['lower_tail'],r['upper_tail']),(1,1))
        self.assertEqual(r['central95_count'],[1,1])
        self.assertEqual(r['sd'],0)
    def test_invalid_inputs(self):
        for p in [[float('nan')],[-.1],[1.1]]:
            with self.assertRaises(ValueError):poisson_binomial(p,0)
        with self.assertRaises(ValueError):wilson(2,1)
    def test_fixed_cohort_and_leave_out(self):
        r=audit(Path('recovered'))
        self.assertEqual(r['all']['n'],119)
        self.assertEqual(sum(v['n'] for v in r['bins'].values()),119)
        self.assertLess(r['leave_out']['2025']['brier_gain'],0)
        self.assertTrue(all(v['overprediction']>0 for v in r['seasons'].values()))
    def test_changed_original(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'holdout.csv').write_text('changed')
            with self.assertRaisesRegex(ValueError,'changed holdout'):audit(p)
if __name__=='__main__':unittest.main()
