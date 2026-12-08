import csv,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from cash_attribution import attach,FIELDS
from render_betsheet import consolidate
class Cash(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.p=Path(self.t.name)/'cash.csv'
        self.r=dict(zip(FIELDS,['release','Spread','Strong','REVIEWED_EXACT_SEGMENT','PARTIAL','3','-1537','2026-11-10','2026-11-15','2026-11-16','fixture']))
        self.row=dict(model_version='release',market='Spread',segment='Strong',period='Full Game',tier='B+')
    def write(self,*rows):
        with self.p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    def test_exact(self):
        self.write(self.r);rows,receipt=attach([self.row,{**self.row,'segment':'Moderate'},{**self.row,'model_version':'other'},{**self.row,'period':'2H'}],self.p,'2026-11-28');self.assertEqual(rows[0]['cash_pnl_per_bet'],-5.12);self.assertEqual(rows[0]['cash_bets'],3);self.assertTrue(all(r['cash_bets'] is None for r in rows[1:]));self.assertEqual(receipt['matched_model_rows'],1)
    def test_tier_not_segment(self):
        self.write({**self.r,'segment':'','verification':'TIER_ONLY'});self.assertIsNone(attach([self.row],self.p,'2026-11-28')[0][0]['cash_pnl'])
    def test_no_lookahead(self):
        self.write({**self.r,'observed_date_ct':'2026-11-28'});self.assertEqual(attach([self.row],self.p,'2026-11-28')[1]['eligible_cohorts'],0)
    def test_duplicate(self):
        self.write(self.r,self.r);self.assertRaises(ValueError,attach,[self.row],self.p,'2026-11-28')
    def test_no_registry(self):self.assertIsNone(attach([self.row],None,'2026-11-28')[0][0]['cash_bets'])
    def test_invalid(self):
        self.write({**self.r,'cash_bets':'0'});self.assertRaises(ValueError,attach,[self.row],self.p,'2026-11-28')
