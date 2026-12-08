import unittest
from gambling.betsheets.ncaafb.r13_ml_recovery import replay

class RecoveryTests(unittest.TestCase):
    def run_case(self, d=300, f=-400, total=50, srs=0, stage='historical_regular_season'):
        return replay(d,f,total,srs,stage=stage)
    def test_uplift(self):
        r=self.run_case()
        self.assertAlmostEqual(r['probability']/(1-r['probability'])/(r['anchor']/(1-r['anchor'])), 1.1051709180756477)
        self.assertFalse(r['release_authorized'])
        self.assertFalse(r['production_authorized'])
    def test_descriptive_boundary(self):
        r=self.run_case(srs=10)
        self.assertEqual(r['probability'],r['anchor'])
        self.assertEqual(r['full_kelly'],0)
    def test_gates(self):
        for d,t in [(249,50),(401,50),(300,44.5),(300,55.5)]:
            self.assertIsNone(self.run_case(d=d,total=t)['ev'])
        for d,t in [(250,45),(400,55)]:
            self.assertEqual(self.run_case(d=d,total=t)['status'],'HISTORICAL_ARITHMETIC_ONLY')
    def test_missing(self):
        self.assertEqual(self.run_case(srs=None)['status'],'MISSING_SRS')
        self.assertEqual(self.run_case(f=None)['status'],'MISSING_INPUT')
    def test_domain(self):
        for stage in ('championship','postseason','unknown'):
            self.assertIsNone(self.run_case(stage=stage)['probability'])
    def test_invalid(self):
        for kw in ({'d':float('nan')},{'f':100},{'srs':float('inf')}):
            with self.assertRaises(ValueError): self.run_case(**kw)
