import sys,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'tools'))
from score_shadow import score,read
class TestAdapter(unittest.TestCase):
    def setUp(self):
        self.q=dict(sport='NCAAFB',tip='2026-11-28 13:00 CT',away='A',home='B',away_line='3',away_spread_odds='-110',home_spread_odds='-110')
        self.f=dict(matchup='A @ B',slope_diff='2.0')
    def run_score(self,**changes):return score([{**self.q,**changes}],[self.f],'2026-11-28')
    def test_integer(self):
        a,h=self.run_score();self.assertGreater(a['p_push'],0);self.assertAlmostEqual(a['p_win']+a['p_push']+h['p_win'],1);self.assertEqual(a['p_push'],h['p_push']);self.assertEqual(a['production'],'NO')
    def test_half(self):self.assertAlmostEqual(self.run_score(away_line='3.5')[0]['p_push'],0)
    def test_quote_change(self):self.assertNotEqual(self.run_score()[0]['p_win'],self.run_score(away_spread_odds='-120')[0]['p_win'])
    def test_line_change(self):self.assertNotEqual(self.run_score()[0]['p_win'],self.run_score(away_line='7')[0]['p_win'])
    def test_missing(self):self.assertIsNone(self.run_score(home_spread_odds='')[0]['ev'])
    def test_second_half(self):self.assertIsNone(self.run_score(period='Second Half')[0]['ev'])
    def test_feature_missing(self):self.assertIsNone(score([self.q],[],'2026-11-28')[0]['ev'])
    def test_date(self):self.assertEqual(score([self.q],[self.f],'2026-11-29'),[])
    def test_duplicate(self):
        with self.assertRaises(ValueError):score([self.q,self.q],[self.f],'2026-11-28')
if __name__=='__main__':unittest.main()
