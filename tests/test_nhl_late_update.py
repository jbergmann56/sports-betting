"""Late-slate official evidence and manual price intake regression tests."""
import json
import unittest
from collections import Counter
from copy import deepcopy

from gambling.betsheets.nhl import official_schedule as official, partial_board as partial, pasted_board as strict

DATE = '2026-12-07'
CAPTURE = '2026-12-07T22:28:00Z'


def game(gid, away, home, start, state='FUT', schedule_state='OK'):
    return dict(id=gid, gameDate=DATE, startTimeUTC=start, gameState=state,
                gameScheduleState=schedule_state, awayTeam={'abbrev':away}, homeTeam={'abbrev':home})


def evidence(*games):
    return json.dumps(dict(currentDate=DATE, games=list(games))).encode()


EARLY = game(2026020001, 'COL', 'NYI', '2026-12-07T18:00:00Z', 'FINAL')
LATE = game(2026020002, 'CBJ', 'TBL', '2026-12-08T00:00:00Z')
LATER = game(2026020003, 'NJD', 'NYR', '2026-12-08T00:00:00Z')
PASTE = '''12/07/2026
6:00 PM
+1.5
-215
-1.5
+178
+117
-137
o 5.5
-103
u 5.5
-117
Columbus Blue Jackets
Tampa Bay Lightning
+ 186
'''
GS = '''Spread
Win
+110
-130
Total
o 18.5
-105
u 18.5
-115
Away Goals
Home Goals
+ 2
NHL Grand Salami - 12/07/26 - All games must go official time
'''


class LateUpdateTests(unittest.TestCase):
    def schedule(self, *games, capture=CAPTURE):
        return official.normalize(evidence(*games), DATE, capture, allow_partial=True)

    def test_default_strict_and_explicit_partial_evidence(self):
        raw = evidence(EARLY, LATE)
        with self.assertRaisesRegex(ValueError, 'pregame'):
            official.normalize(raw, DATE, CAPTURE)
        schedule = self.schedule(EARLY, LATE)
        self.assertEqual(official.verify_saved(raw, schedule), schedule)
        self.assertEqual([g['state'] for g in schedule['games']], ['STARTED','PRE'])
        self.assertEqual(schedule['games'][0]['source_game_state'], 'FINAL')
        with self.assertRaises(ValueError):
            strict.parse(PASTE.encode(), DATE, schedule)

    def test_started_and_unquoted_games_distinct_and_aggregate_blocked(self):
        board, spec, blocked, coverage = partial.parse((GS+PASTE).encode(), DATE, self.schedule(EARLY,LATE,LATER))
        self.assertEqual(len(board),1)
        self.assertEqual(board[0]['quote_away']['ml_price'],117)
        self.assertEqual(board[0]['quote_home']['total_line'],5.5)
        self.assertIsNone(spec)
        self.assertEqual(Counter(r['scoring_status'] for r in blocked),
                         {'BLOCKED_GAME_ALREADY_STARTED':18,'BLOCKED_GAME_NOT_IN_PASTE':18,
                          'BLOCKED_GRAND_SALAMI_INCOMPLETE_SLATE':4})
        self.assertTrue(all(r['american_odds'] is None for r in blocked if r['game']=='COL @ NYI'))
        self.assertTrue(all(r.get('internal_ev') is None and r['authorized_stake_usd']==0 for r in blocked))
        self.assertEqual({r['game']:r['status'] for r in coverage},
                         {'COL @ NYI':'BLOCKED_GAME_ALREADY_STARTED','CBJ @ TBL':'COMPLETE_GAME',
                          'NJD @ NYR':'BLOCKED_GAME_NOT_IN_PASTE'})

    def test_started_game_cannot_be_scored_even_when_pasted(self):
        early = PASTE.replace('6:00 PM','12:00 PM').replace('Columbus Blue Jackets','Colorado Avalanche').replace('Tampa Bay Lightning','New York Islanders')
        with self.assertRaisesRegex(ValueError, 'already started'):
            partial.parse((early+PASTE).encode(), DATE, self.schedule(EARLY,LATE))

    def test_fut_state_after_scheduled_start_is_excluded(self):
        early = dict(EARLY,gameState='FUT')
        schedule = self.schedule(early,LATE)
        self.assertEqual(schedule['games'][0]['state'],'STARTED')
        self.assertEqual(schedule['games'][0]['source_game_state'],'FUT')
        _,_,blocked,_ = partial.parse(PASTE.encode(),DATE,schedule)
        self.assertEqual(len(blocked),18)
        self.assertTrue(all(r['scoring_status']=='BLOCKED_GAME_ALREADY_STARTED' for r in blocked))

    def test_earlier_book_start_is_conservative_cutoff(self):
        schedule = self.schedule(LATE,capture='2026-12-07T23:55:00Z')
        with self.assertRaisesRegex(ValueError,'pregame cutoff'):
            partial.parse(PASTE.replace('6:00 PM','5:50 PM').encode(),DATE,schedule)

    def test_normalized_evidence_tampering_rejected(self):
        schedule = self.schedule(EARLY,LATE)
        raw = evidence(EARLY,LATE)
        changed = deepcopy(schedule)
        changed['games'][0]['state']='PRE'
        with self.assertRaisesRegex(ValueError,'evidence mismatch'):
            official.verify_saved(raw,changed)
        changed = deepcopy(schedule)
        del changed['partial_update']
        with self.assertRaises(ValueError):
            official.verify_saved(raw,changed)
        with self.assertRaises(ValueError):
            partial.parse(PASTE.encode(),DATE,changed)

    def test_postponed_and_unknown_state_still_fail_closed(self):
        for changed in (dict(EARLY,gameScheduleState='PPD'),dict(EARLY,gameState='UNKNOWN')):
            with self.subTest(changed=changed),self.assertRaises(ValueError):
                self.schedule(changed,LATE)

    def test_all_pregame_partial_mode_retains_strict_parity(self):
        raw = evidence(LATE)
        full = official.normalize(raw,DATE,CAPTURE)
        update = self.schedule(LATE)
        expected = strict.parse((GS+PASTE).encode(),DATE,full)
        board,spec,blocked,_ = partial.parse((GS+PASTE).encode(),DATE,update)
        self.assertEqual((board,spec),expected)
        self.assertEqual(blocked,[])


if __name__ == '__main__':
    unittest.main()
