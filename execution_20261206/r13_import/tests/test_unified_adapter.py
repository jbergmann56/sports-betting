import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from score_all import score,ML,OU,CH
class Unified(unittest.TestCase):
    def setUp(self):
        self.q=dict(sport='NCAAFB',tip='2026-11-28 13:00 CT',away='A',home='B',away_line='3',away_spread_odds='-110',home_spread_odds='-110',away_ml='295',home_ml='-380',total='51',over_odds='-110',under_odds='-110')
        self.f=dict(matchup='A @ B',slope_diff='2',z='2',pfpa='45')
    def run_score(self,**changes):return score([{**self.q,**changes}],[self.f],'2026-11-28')
    def test_all_contracts(self):self.assertEqual(len(self.run_score()),10)
    def test_conditional(self):
        r=next(x for x in self.run_score() if x['model_version']==CH and x['side']=='Away');self.assertIsNone(r['ev']);self.assertIsNone(r['p_push']);self.assertGreater(r['conditional_probability'],0)
    def test_half(self):
        r=next(x for x in self.run_score(away_line='3.5') if x['model_version']==CH and x['side']=='Away');self.assertIsNotNone(r['ev']);self.assertEqual(r['p_push'],0)
    def test_ml_withheld(self):self.assertTrue(all(x['ev'] is None for x in self.run_score() if x['model_version']==ML))
    def test_totals(self):
        r=next(x for x in self.run_score(total='51.5') if x['model_version']==OU and x['side']=='Under');self.assertAlmostEqual(r['ev'],.04132231404958675);self.assertEqual(r['adjusted_kelly'],0)
    def test_shadow(self):
        r=[x for x in self.run_score() if 'SHADOW' in x['model_version']];self.assertEqual(len(r),2);self.assertAlmostEqual(sum(x['p_win'] for x in r)+r[0]['p_push'],1)
    def test_second_half(self):self.assertTrue(all(x['ev'] is None for x in self.run_score(period='2H')))
    def test_unpriced(self):self.assertTrue(all(x['ev'] is None for x in self.run_score(away_ml='') if x['model_version']==ML))
    def test_duplicate(self):
        with self.assertRaises(ValueError):score([self.q,self.q],[self.f],'2026-11-28')
    def test_no_production(self):self.assertTrue(all(x['production']=='NO' for x in self.run_score()))
if __name__=='__main__':unittest.main()
