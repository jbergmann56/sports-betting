import unittest
from n26_feature_support_audit import finite,quantile,deduplicate,summarize

class FeatureTests(unittest.TestCase):
    def test_linear_quantile_oracle(self):
        self.assertEqual(quantile([0,10,20,30],.25),7.5)
        self.assertEqual(quantile([9],.75),9)
    def test_missing_and_nonfinite_not_imputed(self):
        for value in ('',None,'NaN','inf'):
            with self.assertRaises(ValueError):finite(value)
    def test_market_triplicate_is_one_game(self):
        rows=[dict(year='2024',event='a',market=m,week='8',phase='regular',strength='1',points='50') for m in ('Moneyline','Spread','Total')]
        self.assertEqual(len(deduplicate(rows)),1)
        with self.assertRaises(ValueError):deduplicate(rows+[rows[0]])
        with self.assertRaises(ValueError):deduplicate(rows[:-1])
    def test_cross_market_feature_conflict_rejected(self):
        rows=[dict(year='2024',event='a',market=m,week='8',phase='regular',strength=str(i),points='50') for i,m in enumerate(('Moneyline','Spread','Total'))]
        with self.assertRaises(ValueError):deduplicate(rows)
    def test_reflection_does_not_double_games_and_boundaries_inclusive(self):
        b=[dict(strength=-10,points=40),dict(strength=5,points=60)]
        g=summarize([dict(strength=10,points=60),dict(strength=11,points=61)],b)
        self.assertEqual(g['n'],2);self.assertEqual(g['outside_raw_strength_range'],2)
        self.assertEqual(g['outside_reflected_strength_range'],1);self.assertEqual(g['outside_points_range'],1)
        self.assertEqual(g['outside_reflected_rectangle'],1)
if __name__=='__main__':unittest.main()
