import csv,json,unittest
from pathlib import Path
from decimal import Decimal
from copy import deepcopy
from scripts.research.ncaafb_five_final_increment import outcome,vector,score_game,summarize

class IncrementTests(unittest.TestCase):
    def test_signed_lines_and_refund(self):
        self.assertEqual(outcome('Spread','6',14,20),1)
        self.assertEqual(outcome('Total','34.5',14,20),2)
    def test_invalid_vector_rejected(self):
        with self.assertRaisesRegex(ValueError,'invalid vector'):vector(dict(raw_p_win='.6',raw_p_push='.2',raw_p_loss='.6'),'raw')
    def test_original_sides_and_opposite_vectors(self):
        f=list(csv.DictReader(Path('r23raw/forward.csv').read_text(encoding='utf-8-sig').splitlines()))
        game=[r for r in f if r['espn_id']=='401874417'];game[0]['raw_p_win']='.9'
        with self.assertRaises(ValueError):score_game(game,14,20,'2026-12-20T04:48:29.002828+00:00')
    def test_later_quote_rejected(self):
        f=list(csv.DictReader(Path('r23raw/forward.csv').read_text(encoding='utf-8-sig').splitlines()));game=[r for r in f if r['espn_id']=='401874417'];game[0]['quote_as_of_utc']='2026-12-28T13:30:02+00:00'
        with self.assertRaisesRegex(ValueError,'original quote'):score_game(game,14,20,'2026-12-20T04:48:29.002828+00:00')
    def test_new_scores_decimal_oracle_and_old_immutability(self):
        p=json.loads(Path('m_prior10.json').read_text());r=json.loads(Path('docs/research/ncaafb/evidence/five_final_increment_20261231_0000.json').read_text())
        self.assertEqual(r['canonical_scores'][:30],p['canonical_scores'])
        self.assertEqual(len(r['new_canonical_scores']),15)
        self.assertEqual(r['coverage'],dict(FINAL=15,PENDING=18,QUARANTINED_START_CHANGE=1))
        for m in ['Moneyline','Spread','Total']:
            rows=[x for x in r['canonical_scores'] if x['market']==m]
            expected=sum(Decimal(str(x['P7_brier'])) for x in rows)/15
            actual=next(x['P7'] for x in r['combined_summary'] if x['market']==m and x['metric']=='brier')
            self.assertLess(abs(expected-Decimal(str(actual))),Decimal('1e-14'))

if __name__=='__main__':unittest.main()
