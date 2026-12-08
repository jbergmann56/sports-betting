import argparse
import contextlib
import io
import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch
from gambling.betsheets.nfl.daily_cli import register_nfl_daily


class DailyCliTests(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()
        register_nfl_daily(self.parser.add_subparsers(dest='command', required=True))
        self.argv = ['nfl-daily', '--archive', 'v1.zip', '--capture', 'capture',
                     '--history', 'history.csv', '--reference', 'reference.csv',
                     '--season', '2026', '--week', '11', '--cutoff',
                     '2026-11-18T14:04:46+00:00', '--output', 'fresh']

    def execute(self, args=(), status='EXTERNAL_REPLAY_NOT_CERTIFIED', mode='RESEARCH_REPLAY', **changes):
        parsed = self.parser.parse_args(self.argv + list(args))
        result = {k: dict(production_authority=False, wagering_authorized=False)
                  for k in ('scoring', 'presentation')}
        result['scoring'].update(status=status, **changes)
        result['presentation']['mode'] = mode
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch('gambling.betsheets.nfl.daily_cli._run', return_value=result) as call, contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = parsed.handler(parsed, None)
        return code, call, stdout.getvalue(), stderr.getvalue()

    def test_default_strict(self):
        code, call, out, err = self.execute(status='BLOCKED_NO_SCORING', mode='AUDIT_ONLY')
        self.assertEqual(code, 2)
        self.assertFalse(call.call_args.kwargs['research_replay'])
        self.assertEqual(json.loads(out)['presentation']['mode'], 'AUDIT_ONLY')
        self.assertFalse(err)

    def test_explicit_research_and_optional_arguments(self):
        code, call, out, err = self.execute(['--research-replay', '--previous', 'prior/scoring', '--nfelo', 'nfelo.csv', '--final-observations', 'finals.csv', '--timeout', '30'])
        self.assertEqual(code, 0)
        call.assert_called_once_with(Path('v1.zip'), Path('capture'), Path('history.csv'), Path('reference.csv'), 2026, 11, '2026-11-18T14:04:46+00:00', Path('fresh'), previous=Path('prior/scoring'), final_observations=Path('finals.csv'), nfelo=Path('nfelo.csv'), research_replay=True, timeout=30)
        self.assertEqual(json.loads(out)['scoring']['status'], 'EXTERNAL_REPLAY_NOT_CERTIFIED')

    def test_required_input(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            self.parser.parse_args(self.argv[:-2])
        self.assertEqual(e.exception.code, 2)

    def test_invalid_week(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.parser.parse_args(self.argv + ['--week', '7'])

    def test_invalid_timeout(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.parser.parse_args(self.argv + ['--timeout', '0'])

    def test_unexpected_status(self):
        code, _, out, err = self.execute(status='UNEXPECTED')
        self.assertEqual(code, 1); self.assertFalse(out); self.assertEqual(json.loads(err)['status'], 'FAILED')

    def test_mismatched_presentation(self):
        self.assertEqual(self.execute(mode='AUDIT_ONLY')[0], 1)

    def test_authority_rejected(self):
        self.assertEqual(self.execute(wagering_authorized=True)[0], 1)

    def test_errors(self):
        parsed = self.parser.parse_args(self.argv)
        for exc in (FileExistsError('existing'), ValueError('invalid'), ImportError('dependency'), subprocess.TimeoutExpired('scorer', 1)):
            with self.subTest(exc=type(exc).__name__), patch('gambling.betsheets.nfl.daily_cli._run', side_effect=exc), contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(parsed.handler(parsed), 1)
                self.assertEqual(json.loads(err.getvalue())['status'], 'FAILED')


if __name__ == '__main__':
    unittest.main()
