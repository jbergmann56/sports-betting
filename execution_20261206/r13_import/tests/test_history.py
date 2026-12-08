import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from history import paper_registry,attach,SH
from score_all import read
class History(unittest.TestCase):
    def test_registry(self):
        r=next(x for x in paper_registry() if x['model_version']==SH);self.assertEqual(r['paper_bets'],10)
    def test_join(self):
        rows=read(ROOT/'evidence/unified_user_board_20261128.csv');out=attach(rows);self.assertEqual(len(rows),len(out));hits=[r for r in out if r['paper_bets']];self.assertEqual(len(hits),1);self.assertEqual(hits[0]['selection'],'Stanford');self.assertTrue(all(not r['cash_bets'] for r in out));self.assertTrue(all(a['ev']==b['ev'] for a,b in zip(rows,out)))
    def test_temporal(self):
        r=next(r for r in read(ROOT/'evidence/unified_user_board_20261128.csv') if r['model_version']==SH and r['selection']=='Stanford');r['date']='2026-11-20';self.assertFalse(attach([r])[0]['paper_bets'])
if __name__=='__main__':unittest.main()
