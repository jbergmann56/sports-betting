import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from score_all import score,read
from render_betsheet import consolidate
class Renderer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=score(read(ROOT/'data/snapshots/20261128/board_normalized.csv'),read(ROOT/'data/feature_audit/cfb_board_features_research.csv'),'2026-11-28')
    def test_contract_count(self):
        key=lambda r:tuple(r[k] for k in ('date','tip','matchup','period','market','side','line','odds'))
        self.assertEqual(len({key(r) for r in self.rows}),258)
        self.assertEqual(len({key(r) for r in self.rows if r['odds'] is not None}),256)
        self.assertEqual(len(self.rows),420)
    def test_unsupported(self):
        self.assertTrue(all(r['ev'] is None for r in self.rows if r['period']=='2H'))
    def test_consolidation(self):
        r=consolidate(self.rows);self.assertEqual(len(r),2);self.assertEqual(r[0]['selection'],'Stanford');self.assertEqual(r[1]['selection'],'Under');self.assertEqual(r[0]['champion_ev'],None);self.assertIsNotNone(r[0]['shadow_v3_ev']);self.assertEqual(r[1]['shared_model'],'Yes');self.assertEqual(r[1]['adjusted_kelly'],0)
    def test_no_cash_invention(self):self.assertTrue(all(r['cash_bets'] is None and r['cash_pnl'] is None for r in self.rows))
if __name__=='__main__':unittest.main()
