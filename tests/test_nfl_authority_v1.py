"""External-fixture tests for the standalone V1 output adapter.

Set NFL_V1_REPLAY_DIR to a verified V1 extraction after running run_r8.sh.
No private archives are committed to Git.
"""
import os
import unittest
from pathlib import Path
from gambling.betsheets.nfl.authority_v1 import adapt, read

ROOT = Path(os.environ.get('NFL_V1_REPLAY_DIR', ''))
@unittest.skipUnless(os.environ.get('NFL_V1_REPLAY_DIR'), 'Verified V1 replay directory required')
class TestV1(unittest.TestCase):
    def setUp(self):
        self.q=read(ROOT/'inputs/quotes.csv');self.r=read(ROOT/'replay12/ledger.csv')
    def test_full_board(self):
        rows=adapt(self.q,self.r);self.assertEqual(len(rows),132)
        self.assertTrue(all(r['release_wager_authorized'] is False for r in rows))
        self.assertTrue(all(r['adjusted_kelly'] is None for r in rows))
    def test_tie_refund(self):
        rows=adapt(self.q,self.r);ml=[r for r in rows if r['market']=='Moneyline' and r['ev'] is not None]
        self.assertTrue(ml);self.assertTrue(all(r['ev_basis']=='CONDITIONAL_DECISIVE' and r['p_push'] is None for r in ml))
    def test_missing_ledger(self):
        with self.assertRaisesRegex(ValueError,'Incomplete ledger'):adapt(self.q,self.r[:-1])
    def test_duplicate_quote(self):
        with self.assertRaisesRegex(ValueError,'Duplicate quote'):adapt(self.q+[self.q[0]],self.r)
    def test_price_mismatch(self):
        self.r[0]['odds']='-101'
        with self.assertRaisesRegex(ValueError,'Unmatched'):adapt(self.q,self.r)
    def test_authorization_rejected(self):
        self.r[0]['authorization']='CERTIFIED'
        with self.assertRaisesRegex(ValueError,'authorized'):adapt(self.q,self.r)
    def test_ev_tampering(self):
        r=next(r for r in self.r if r['conditional_p']);r['conditional_ev']='0.123456'
        with self.assertRaisesRegex(ValueError,'Pricing parity'):adapt(self.q,self.r)
    def test_poststart(self):
        self.q[0]['book_quote_utc']='2026-12-01T00:00:00Z'
        with self.assertRaisesRegex(ValueError,'Post-start'):adapt(self.q,self.r)
    def test_receipt_not_effective(self):
        rows=adapt(read(ROOT/'inputs/nov17_quotes.csv'),read(ROOT/'nov17_replay/ledger.csv'))
        self.assertTrue(all(r['nfl_quote_observed_utc'] and not r['quote_as_of_utc'] for r in rows))
    def test_four_boards(self):
        for d,q,n in [('replay11','week11_quotes.csv',144),('replay12','quotes.csv',132),('nov17_replay','nov17_quotes.csv',132),('nov18_replay','nov18_quotes.csv',156)]:
            with self.subTest(board=d):
                rows=adapt(read(ROOT/'inputs'/q),read(ROOT/d/'ledger.csv'))
                self.assertEqual(len(rows),n)
                self.assertFalse(any(r['status']=='PRODUCTION_QUALIFIED' for r in rows))
if __name__=='__main__':unittest.main()
