"""Keep unmatched Bovada contracts visible and explicitly blocked."""
import csv
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.nfl.manual_v1 import export, normalize
from gambling.betsheets.nfl.manual_run import assemble
from gambling.betsheets.nfl.operational_preflight import preflight


def board(day='12/6/2026', time='12:00 PM', away='Kansas City Chiefs', home='Los Angeles Rams'):
    return '\n'.join([
        day, time,
        '-3.5', '-110', '+3.5', '-110', '+135', '-155',
        'o 45.5', '-110', 'u 45.5', '-110', away, home,
    ])


def historical_game(game_id='2026_13_KC_LA', gameday='2026-12-03', gametime='20:15'):
    return dict(game_id=game_id, season='2026', game_type='REG', week='13',
                away_team='KC', home_team='LA', gameday=gameday, gametime=gametime,
                away_score='', home_score='')


class ManualParserTests(unittest.TestCase):
    def test_unmatched_schedule_preserves_six_quotes_without_fabricating_event(self):
        history = [historical_game()]
        rows, report = normalize(board(), history, [], 2026, '2026-12-06')

        self.assertEqual((report['games'], report['resolved_games'], report['unresolved_games']), (1, 0, 1))
        self.assertEqual(report['contracts'], 6)
        self.assertEqual(report['ready_contracts'], 0)
        self.assertEqual({row['schedule_status'] for row in rows}, {'UNRESOLVED'})
        self.assertEqual({row['event_id'] for row in rows}, {''})
        self.assertEqual({row['tip_ct'] for row in rows}, {''})
        self.assertEqual({row['input_status'] for row in rows}, {'BLOCKED'})
        self.assertTrue(all('MISSING_OR_AMBIGUOUS_SCHEDULE_MATCH' in row['input_blockers'] for row in rows))
        self.assertEqual({row['odds'] for row in rows}, {-110, 135, -155})
        self.assertEqual({row['line'] for row in rows if row['market'] == 'Spread'}, {-3.5, 3.5})
        self.assertEqual({row['pasted_tip'] for row in rows}, {'2026-12-06 12:00 PM'})

    def test_known_schedule_still_resolves_and_retains_kickoff_gate(self):
        history = [historical_game(gameday='2026-12-06', gametime='13:00')]
        reference = [dict(game_id='2026_13_KC_LA', kickoff_independently_verified='false')]
        rows, report = normalize(board(time='12:00 PM'), history, reference, 2026, '2026-12-06')

        self.assertEqual((report['resolved_games'], report['unresolved_games'], report['contracts']), (1, 0, 6))
        self.assertEqual({row['event_id'] for row in rows}, {'2026_13_KC_LA'})
        self.assertEqual({row['tip_ct'] for row in rows}, {'2026-12-06 12:00 CT'})
        self.assertTrue(all('TARGET_KICKOFF_NOT_INDEPENDENTLY_VERIFIED' in row['input_blockers'] for row in rows))

    def test_export_keeps_unresolved_contracts_only_in_audit_all_contracts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            history_path = root / 'history.csv'
            reference_path = root / 'reference.csv'
            game = historical_game()
            with history_path.open('w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=list(game))
                writer.writeheader()
                writer.writerow(game)
            with reference_path.open('w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['game_id', 'kickoff_independently_verified'])
                writer.writeheader()
            out = root / 'board'
            report = export(board(), history_path, reference_path, 2026, '2026-12-06', out)
            with (out / 'all_contracts.csv').open(newline='', encoding='utf-8') as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 6)
            self.assertTrue(all(r['schedule_status'] == 'UNRESOLVED' for r in rows))
            self.assertFalse(any(p.name.startswith('week') for p in out.iterdir()))
            self.assertEqual(report['blocked_games'], {rows[0]['game_key']: ['MISSING_OR_AMBIGUOUS_SCHEDULE_MATCH']})

    def test_unresolved_contracts_assemble_as_two_blocked_model_rows_each(self):
        quotes, report = normalize(board(), [historical_game()], [], 2026, '2026-12-06')
        reason = ';'.join(report['blocked_games'][quotes[0]['game_key']])
        ledger = assemble(quotes, [], {quotes[0]['game_key']: reason})

        self.assertEqual(len(ledger), 12)
        self.assertEqual({row['status'] for row in ledger}, {'BLOCKED_NO_SCORING'})
        self.assertEqual({row['authorization'] for row in ledger}, {'NOT_CERTIFIED'})
        self.assertEqual({row['event_id'] for row in ledger}, {''})
        self.assertEqual({row['week'] for row in ledger}, {None})
        self.assertTrue(all(row['input_blockers'] == reason for row in ledger))

    def test_preflight_reports_unmatched_game_as_blocked_instead_of_aborting(self):
        game = historical_game()
        report = preflight(
            board(), [game], [], [game], slate_date='2026-12-06',
            cutoff='2026-12-05T08:00:00-06:00', paste_received='2026-12-05T07:45:00-06:00',
        )

        self.assertEqual(report['contracts'], 6)
        self.assertEqual((report['candidate_games'], report['blocked_games']), (0, 1))
        self.assertEqual(report['games'][0]['status'], 'BLOCKED')
        self.assertIsNone(report['games'][0]['tip_ct'])
        self.assertIn('MISSING_OR_AMBIGUOUS_SCHEDULE_MATCH', report['games'][0]['blockers'])


if __name__ == '__main__':
    unittest.main()

