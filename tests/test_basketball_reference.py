import csv
import hashlib
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.results import basketball_reference as bref
from gambling.results.espn import NBA_HISTORY_COLUMNS


def schedule(rows):
    body = ['<table id="schedule"><tbody>']
    for day, away, home, a_score, h_score, gid in rows:
        body.append('<tr>')
        body.append(f'<th data-stat="date_game" csk="{gid}">{day}</th>')
        body.append(f'<td data-stat="visitor_team_name">{away}</td>')
        body.append(f'<td data-stat="visitor_pts">{a_score}</td>')
        body.append(f'<td data-stat="home_team_name">{home}</td>')
        body.append(f'<td data-stat="home_pts">{h_score}</td>')
        body.append(f'<td data-stat="box_score_text"><a href="/boxscores/{gid}.html">Box Score</a></td>')
        body.append('</tr>')
    body.append('</tbody></table>')
    return ''.join(body).encode()


class BasketballReferenceTests(unittest.TestCase):
    def test_month_url_uses_nba_season_year_and_checks_period(self):
        self.assertEqual(bref.month_url(2026, 12),
                         'https://www.basketball-reference.com/leagues/NBA_2027_games-december.html')
        self.assertEqual(bref.month_url(2027, 1),
                         'https://www.basketball-reference.com/leagues/NBA_2027_games-january.html')
        with self.assertRaises(bref.ResultsError):
            bref.month_url(2026, 13)

    def test_parse_preserves_scheduled_state_and_box_score_identity(self):
        body = schedule([
            ('2026-11-28', 'Boston Celtics', 'Detroit Pistons', '117', '103', '202611280BOS'),
            ('2026-11-29', 'Atlanta Hawks', 'Philadelphia 76ers', '', '', '202611290ATL'),
        ])
        capture = bref.Capture('2026-11', bref.month_url(2026, 11),
                               '2026-12-06T18:00:00+00:00', body)
        games = bref.parse(capture)
        self.assertEqual(len(games), 2)
        self.assertTrue(games[0].is_final)
        self.assertEqual(games[0].game_id, '202611280BOS')
        self.assertFalse(games[1].is_final)
        self.assertEqual(capture.body_sha256, hashlib.sha256(body).hexdigest())

    def test_refresh_requires_final_overlap_and_adds_only_new_finals(self):
        with tempfile.TemporaryDirectory() as td:
            base_path = Path(td) / 'base.csv'
            with base_path.open('w', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, fieldnames=NBA_HISTORY_COLUMNS, lineterminator='\n')
                w.writeheader()
                w.writerow(dict(game_key='2026-11-28|Boston Celtics|Detroit Pistons', date='2026-11-28',
                                season='2026/2027', away='Boston Celtics', home='Detroit Pistons',
                                away_score='117', home_score='103', source='test', original_game_id='test-1',
                                holdout_flag='False', market_model_eligible='False'))
            body = schedule([
                ('2026-11-28', 'Boston Celtics', 'Detroit Pistons', '117', '103', '202611280BOS'),
                ('2026-11-29', 'Atlanta Hawks', 'Philadelphia 76ers', '115', '110', '202611290ATL'),
            ])
            now = lambda: datetime(2026, 12, 6, tzinfo=timezone.utc)
            feed, captures = bref.refresh_nba_history(base_path, '2026-11-29',
                getter=lambda url: body, now=now)
            self.assertEqual(len(captures), 1)
            self.assertEqual(feed['base_last_date'], '2026-11-28')
            self.assertEqual([r['date'] for r in feed['rows']], ['2026-11-29'])
            self.assertEqual(feed['rows'][0]['original_game_id'], 'BREF-202611290ATL')
            self.assertTrue(feed['rows'][0]['source'].startswith('BASKETBALL_REFERENCE:'))

    def test_refresh_rejects_conflicting_overlap(self):
        with tempfile.TemporaryDirectory() as td:
            base_path = Path(td) / 'base.csv'
            with base_path.open('w', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, fieldnames=NBA_HISTORY_COLUMNS, lineterminator='\n')
                w.writeheader()
                w.writerow(dict(game_key='2026-11-28|Boston Celtics|Detroit Pistons', date='2026-11-28',
                                season='2026/2027', away='Boston Celtics', home='Detroit Pistons',
                                away_score='117', home_score='103', source='test', original_game_id='test-1',
                                holdout_flag='False', market_model_eligible='False'))
            body = schedule([('2026-11-28', 'Boston Celtics', 'Detroit Pistons',
                              '116', '103', '202611280BOS')])
            with self.assertRaisesRegex(bref.ResultsError, 'disagree'):
                bref.refresh_nba_history(base_path, '2026-11-28', getter=lambda url: body)


if __name__ == '__main__':
    unittest.main()
