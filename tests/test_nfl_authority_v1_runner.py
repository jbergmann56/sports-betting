"""Run the pinned archived-replay application boundary, without SQLite."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from gambling.betsheets.nfl.authority_v1_runner import BOARDS, run_authority_v1

@unittest.skipUnless(os.environ.get('NFL_V1_ARCHIVE'), 'Pinned external V1 archive required')
class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.archive = Path(os.environ['NFL_V1_ARCHIVE'])

    def test_all_four_research_replays(self):
        for board, count in [('replay11',144),('replay12',132),('nov17_replay',132),('nov18_replay',156)]:
            with self.subTest(board=board):
                out = self.root/board
                report = run_authority_v1(self.archive,board,out,research_replay=True)
                self.assertEqual(report['status'],'RESEARCH_REPLAY_VERIFIED_NOT_CERTIFIED')
                self.assertEqual(report['model_rows'],count)
                self.assertEqual(report['verified_payload_files'],83)
                self.assertFalse(report['wagering_authorized'])
                self.assertTrue((out/'shared_sheet.csv').is_file())
                self.assertTrue((out/'v1_output/betsheet.xlsx').is_file())
                self.assertEqual(report,json.loads((out/'run_report.json').read_text()))
                self.assertEqual(len(report['executions']),2 if board=='nov18_replay' else 1)
                self.assertTrue(all(e['verified_outputs']==16 for e in report['executions']))

    def test_all_four_default_strict(self):
        for board in BOARDS:
            with self.subTest(board=board):
                out=self.root/board
                report=run_authority_v1(self.archive,board,out)
                self.assertEqual(report['status'],'BLOCKED_NO_SCORING')
                self.assertEqual(report['model_rows'],0)
                self.assertEqual(len(report['executions']),1)
                self.assertFalse((out/'shared_sheet.csv').exists())
                self.assertFalse((out/'v1_output').exists())
                self.assertTrue((out/'chronology_report.json').is_file())

    def test_tampered_archive(self):
        bad=self.root/'bad.zip';bad.write_bytes(self.archive.read_bytes()+b'x')
        out=self.root/'bad'
        with patch('gambling.betsheets.nfl.authority_v1_runner.subprocess.run') as call:
            with self.assertRaisesRegex(ValueError,'SHA-256 mismatch'):
                run_authority_v1(bad,'replay12',out,research_replay=True)
            call.assert_not_called()
        self.assertFalse((out/'shared_sheet.csv').exists())
        self.assertEqual(json.loads((out/'run_report.json').read_text())['status'],'FAILED')

    def test_output_not_overwritten(self):
        out=self.root/'existing';out.mkdir();(out/'sentinel').write_text('unchanged')
        with self.assertRaises(FileExistsError):run_authority_v1(self.archive,'replay12',out)
        self.assertEqual((out/'sentinel').read_text(),'unchanged')

    def test_unknown_board(self):
        out=self.root/'unknown'
        with self.assertRaisesRegex(ValueError,'Unknown archived'):run_authority_v1(self.archive,'future',out)
        self.assertFalse(out.exists())

    def test_timeout_no_sheet(self):
        import subprocess
        out=self.root/'timeout'
        with patch('gambling.betsheets.nfl.authority_v1_runner.subprocess.run',side_effect=subprocess.TimeoutExpired('runner',1)):
            with self.assertRaises(subprocess.TimeoutExpired):run_authority_v1(self.archive,'replay12',out,research_replay=True)
        self.assertFalse((out/'shared_sheet.csv').exists())
        self.assertEqual(json.loads((out/'run_report.json').read_text())['status'],'FAILED')
