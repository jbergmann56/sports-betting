import unittest
from validate_pregame import audit
class Tests(unittest.TestCase):
 def setUp(self):
  self.r=dict(game_id='a',espn_game_id='1',start_time_utc='2026-11-30T23:00Z',season_week='5',away_games_before='7',home_games_before='0',neutral_site='False',schedule_verified='true',counts_verified='true',week_verified='true',quote_verified='true')
 def test_valid(self): self.assertEqual(audit([self.r])[0]['status'],'INPUT_GATE_PASSED')
 def test_missing(self): self.r['espn_game_id']='';self.assertIn('MISSING_ESPN_GAME_ID',audit([self.r])[0]['reasons'])
 def test_unverified(self): self.r['counts_verified']='false';self.assertIn('UNVERIFIED_COUNTS',audit([self.r])[0]['reasons'])
 def test_duplicate(self): self.assertIn('DUPLICATE_EVENT_ID',audit([self.r,self.r])[1]['reasons'])
 def test_negative(self): self.r['away_games_before']='-1';self.assertIn('INVALID_AWAY_GAMES_BEFORE',audit([self.r])[0]['reasons'])
 def test_invalid_start_time(self): self.r['start_time_utc']='not-a-time';self.assertIn('INVALID_START_TIME_UTC',audit([self.r])[0]['reasons'])
 def test_invalid_scoring_timestamp(self): self.r['scoring_timestamp_utc']='not-a-time';self.assertIn('INVALID_SCORING_TIMESTAMP_UTC',audit([self.r])[0]['reasons'])
