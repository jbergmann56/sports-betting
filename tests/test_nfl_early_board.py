"""Regression for manual boards observed before their scheduled slate date."""
import unittest
from unittest.mock import patch
try:
    from gambling.betsheets.nfl import operational_preflight as op
except ImportError:
    import operational_preflight as op

class EarlyBoardTests(unittest.TestCase):
    def setUp(self):
        self.gid='2026_13_CIN_CLE'
        self.game=dict(game_id=self.gid,season='2026',game_type='REG',week='13',away_team='CIN',home_team='CLE',away_score='',home_score='')
        self.rows=[dict(game_key=self.gid,tip_ct='2026-12-06 12:00 CT')]
        self.norm=dict(blocked_games={},paste_sha256='fixture')
    def check(self,cutoff='2026-12-04T08:00:00-06:00',receipt='2026-12-04T07:37:00-06:00'):
        with patch.object(op,'normalize',return_value=(self.rows,self.norm)):
            return op.preflight('fixture',[self.game],[],[self.game],slate_date='2026-12-06',cutoff=cutoff,paste_received=receipt)
    def test_friday_board_for_sunday(self):
        r=self.check();self.assertEqual(r['candidate_games'],1);self.assertEqual(r['paste_age_seconds'],1380);self.assertFalse(r['odds_freshness_certified'])
    def test_receipt_after_cutoff_rejected(self):
        with self.assertRaisesRegex(ValueError,'after audit cutoff'):self.check(receipt='2026-12-04T08:01:00-06:00')
    def test_kickoff_still_blocked(self):
        r=self.check(cutoff='2026-12-06T12:00:00-06:00');self.assertEqual(r['blocked_games'],1);self.assertIn('AT_OR_AFTER_SCHEDULED_KICKOFF',r['games'][0]['blockers'])

if __name__=='__main__':unittest.main()
