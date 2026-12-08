import unittest
from types import SimpleNamespace

from gambling.betsheets.nfl.chat_view import build
from gambling.betsheets.nfl.manual_run import board_coverage


def read_ev(row):
    return row['ev'], None


class BoardCoverageTest(unittest.TestCase):
    def test_distinguishes_all_board_statuses(self):
        for values, scorer_rows, positive_rows, expected in [
            ((None, None), 0, 0, 'BLOCKED'),
            ((None, None), 2, 0, 'MODEL_EV_UNAVAILABLE'),
            ((None, -0.1), 1, 0, 'INSUFFICIENT_MODEL_COVERAGE'),
            ((0.0, -0.1), 2, 0, 'PASS'),
            ((None, 0.1), 1, 1, 'POSITIVE_SIGNALS_AVAILABLE'),
        ]:
            with self.subTest(expected=expected):
                roles = ('CHAMPION', 'CHALLENGER')
                ledger = [dict(role=role, ev=value) for role, value in zip(roles, values)]
                result = board_coverage(ledger, read_ev, scorer_rows, positive_rows)
                self.assertEqual(result['board_status'], expected)
                self.assertEqual(result['model_ev_coverage']['by_role'], {
                    role: {'numerical': int(value is not None), 'total': 1}
                    for role, value in zip(roles, values)
                })
                self.assertEqual(result['model_ev_coverage']['unavailable_records'], values.count(None))

    def test_chat_preserves_partial_coverage_when_positive_view_is_empty(self):
        champion = dict(role='CHAMPION', ev=None, status='BLOCKED_NO_SCORING')
        challenger = dict(role='CHALLENGER', ev=-0.1, status='SCORED')
        ledger = [champion, challenger]
        frozen = SimpleNamespace(
            compact=lambda rows, context: ([dict(CHAMPION=champion, CHALLENGER=challenger)], [], []),
            ev=read_ev,
        )
        report = dict(previous_supplied=False, model_rows=2, contracts=1, positive_records=0,
                      blocked_rows=1, slate_date='2026-11-30', status='RESEARCH_REPLAY_NOT_CERTIFIED',
                      **board_coverage(ledger, read_ev, 1, 0))
        payload = build(ledger, frozen, report)
        self.assertEqual(payload['rows'], [])
        self.assertEqual(payload['board_status'], 'INSUFFICIENT_MODEL_COVERAGE')
        self.assertEqual(payload['model_ev_coverage'], report['model_ev_coverage'])
