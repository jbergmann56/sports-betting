"""Phase 11 presentation and workstream boundaries."""
import unittest
from pathlib import Path

from gambling.pipeline.nfl_view import review_rows
from scripts.nfl_inline import project, render, windows
from tests.test_nfl_phase4 import board


class Phase11(unittest.TestCase):
    def setUp(self):
        self.rows = board()
        self.review = review_rows(self.rows, None)

    def test_boundaries(self):
        root = Path(__file__).resolve().parents[1]
        for name in ['AGENTS.md', 'CLAUDE.md', 'docs/betsheets/shared-contract.md',
                     'docs/handoff/RESEARCH_TO_DEVELOPMENT.md',
                     *(f'docs/sports/{s}.md' for s in ('nba', 'ncaabb', 'ncaafb', 'nhl', 'nfl'))]:
            self.assertIn('engineering-policy.md#betsheet-and-modeling-sessions',
                          (root / name).read_text(encoding='utf8'))
        roadmap = (root / 'ROADMAP.md').read_text(encoding='utf8')
        for phase in range(11, 16):
            self.assertIn(f'### NFL Phase {phase} —', roadmap)

    def test_projection(self):
        self.rows[0]['status_reason'] = 'BLOCKED </script>'
        self.review = review_rows(self.rows, None)
        rows = project(self.rows[::-1], self.review)
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum((r['ev'] or 0) > 0 for r in rows), 2)
        self.assertIn('3:00 PM', rows[0]['time'])
        self.assertIn('BLOCKED', str(rows))
        self.assertIn('Segment P&L per bet', str(rows))
        self.assertTrue(all(r['year'] is None for r in rows))
        self.assertNotIn('BLOCKED </script>', render('R', 15, rows, 'Unavailable'))
        self.assertTrue(all(r['diagnostic'] for r in rows if r['full'] is not None))

    def test_fail_closed(self):
        for bad in (self.review[:-1], self.review + self.review[:1],
                    [dict(self.review[0], EV=777)] + self.review[1:]):
            with self.assertRaises(ValueError):
                project(self.rows, bad)

    def test_cash_coverage(self):
        group = dict(kind='signal', signal_basis='ORIGINAL_MODEL', role='CHAMPION',
                     release='A', tier='B+', segment='B+', market='Total', bets=2, pnl_usd=0)
        report = dict(scope='PRIVATE_NFL_ORIGINAL_PREBET', accounts_run=7, link_run=1,
                      exports=[dict(from_utc='2026-09-20T05:00:00Z', to_utc='2026-12-15T14:00:00Z')],
                      windows={'2026-12-13/4w': dict(nonadditive_views=[group, dict(group, kind='against_model')]),
                               'to_date': dict(nonadditive_views=[group])})
        meta = dict(run_id=7, link_run_id=1)
        four, year, note = windows(report, meta)
        self.assertEqual(list(four.values()), [dict(bets=2, pnl=0)])
        self.assertEqual(year, four)
        self.assertIn('2026-09-20', note)
        with self.assertRaises(ValueError):
            windows(report, dict(meta, run_id=8))
        report['exports'][0]['from_utc'] = '2026-01-01T06:00:00Z'
        self.assertEqual(windows(report, meta)[1], {})
        report['exports'][0]['from_utc'] = '2026-09-19T05:00:00Z'
        self.assertEqual(windows(report, meta)[1], four)
        report['windows']['to_date']['nonadditive_views'].append(group)
        with self.assertRaises(ValueError):
            windows(report, meta)
