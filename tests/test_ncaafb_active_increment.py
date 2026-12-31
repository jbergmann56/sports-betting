import csv,json,unittest
from pathlib import Path
from decimal import Decimal
from scripts.research.ncaafb_active_increment import score,binary

class ActiveIncrementTests(unittest.TestCase):
    def setUp(self):
        self.rec=json.loads(Path('a1raw/receipt.json').read_text())
        self.r=next(r for r in csv.DictReader(Path('a1raw/forward.csv').read_text(encoding='utf-8-sig').splitlines()) if r['espn_id']=='401874417')
        self.q=list(csv.DictReader(Path('a1raw/quote_evidence.csv').read_text(encoding='utf-8-sig').splitlines()))
        self.final=dict(away=14,home=20)
    def test_own_anchor_and_orientation(self):
        out=score(self.r,self.q,self.final,self.rec)
        self.assertAlmostEqual(out['active_brier'],float(self.r['active_win'])**2)
    def test_later_quote_rejected(self):
        next(q for q in self.q if q['event_id']==self.r['event_id'] and q['market']=='Moneyline')['snapshot_as_of_utc']='2026-12-28T13:30:02+00:00'
        with self.assertRaisesRegex(ValueError,'quote identity/time'):score(self.r,self.q,self.final,self.rec)
    def test_inconsistent_market_anchor_rejected(self):
        self.r['book_win']='.5'
        with self.assertRaisesRegex(ValueError,'market anchor'):score(self.r,self.q,self.final,self.rec)
    def test_invalid_probability_rejected(self):
        with self.assertRaisesRegex(ValueError,'invalid probability'):binary(float('nan'),1)
    def test_old_scores_immutable_and_decimal_aggregation(self):
        prior=json.loads(Path('m_prior10.json').read_text());r=json.loads(Path('docs/research/ncaafb/evidence/active_increment_20261231_0100.json').read_text())
        self.assertEqual(r['active_scores'][:10],prior['active_scores'])
        self.assertEqual(len(r['new_scores']),5)
        expected=sum(Decimal(str(x['active_brier'])) for x in r['active_scores'])/15
        self.assertLess(abs(expected-Decimal(str(r['combined_summary']['models']['active']['brier']))),Decimal('1e-14'))

if __name__=='__main__':unittest.main()
