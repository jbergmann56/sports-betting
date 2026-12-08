"""Synthetic CLI and schedule acceptance tests; no network or live odds."""
import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from gambling.betsheets.nfl.nfelo_ingest import ingest
from gambling.betsheets.nfl.nfelo_schedule import transform


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class IngestTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ref = dict(game_id='2026_13_LV_CLE', week='13', gameday='2026-12-06',
                        gametime_et='13:00', kickoff_independently_verified='True',
                        source_url='https://example.invalid/synthetic', home_score='', away_score='')
        self.f = dict(game_id='2026_13_OAK_CLE', home_line_close='-3',
                      nfelo_home_probability_close='.6', nfelo_home_cover_prob_close='.5',
                      nfelo_home_push_prob_close='.1', nfelo_home_loss_prob_close='.4',
                      nfelo_away_cover_prob_close='.4', nfelo_away_push_prob_close='.1',
                      nfelo_away_loss_prob_close='.5')
        self.a = SimpleNamespace(source=self.root/'source.csv', reference=self.root/'reference.csv',
                                 output=self.root/'out', season=2026, commit='a'*40,
                                 published_utc='2026-12-04T13:00:00Z', retrieved_utc='2026-12-04T14:00:00Z')
        self.write_inputs()

    def write_csv(self, path, rows):
        with path.open('w', newline='', encoding='utf-8') as stream:
            w = csv.DictWriter(stream, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    def write_inputs(self):
        self.write_csv(self.a.source, [self.f])
        self.write_csv(self.a.reference, [self.ref])
        self.a.source_sha256 = digest(self.a.source)
        self.a.reference_sha256 = digest(self.a.reference)

    def test_artifacts_and_hashes(self):
        audit = ingest(self.a)
        self.assertEqual(audit['accepted'], 1)
        self.assertEqual(audit['status'], 'FORECASTS_AVAILABLE')
        self.assertFalse(audit['production_authority'])
        self.assertEqual(audit['normalized_sha256'], digest(self.a.output/'normalized_forecasts.csv'))
        self.assertEqual(audit['schedule_sha256'], digest(self.a.output/'schedule.csv'))
        self.assertEqual(audit, json.loads((self.a.output/'ingestion_report.json').read_text()))
        with (self.a.output/'normalized_forecasts.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(rows[0]['game_key'], self.ref['game_id'])
        self.assertEqual(rows[0]['start_utc'], '2026-12-06T18:00:00+00:00')
        self.assertEqual(rows[0]['source_generated_utc'], '')

    def test_no_admissible_forecasts(self):
        self.a.retrieved_utc = '2026-12-06T18:00:00Z'
        audit = ingest(self.a)
        self.assertEqual(audit['status'], 'NO_ADMISSIBLE_FORECASTS')
        self.assertEqual(audit['reason_counts'], {'NOT_OBSERVED_PREGAME': 1})
        self.assertEqual(len((self.a.output/'normalized_forecasts.csv').read_text().splitlines()), 1)

    def test_reference_hash_rejection(self):
        self.a.reference_sha256 = 'b'*64
        with self.assertRaisesRegex(ValueError, 'UNAPPROVED_INPUT_HASH'):
            ingest(self.a)
        self.assertFalse(self.a.output.exists())

    def test_source_hash_rejection(self):
        self.a.source_sha256 = 'b'*64
        with self.assertRaisesRegex(ValueError, 'UNAPPROVED_INPUT_HASH'):
            ingest(self.a)
        self.assertFalse((self.a.output/'normalized_forecasts.csv').exists())
        self.assertFalse((self.a.output/'ingestion_report.json').exists())

    def test_no_overwrite(self):
        ingest(self.a)
        before = digest(self.a.output/'ingestion_report.json')
        with self.assertRaises(FileExistsError):
            ingest(self.a)
        self.assertEqual(before, digest(self.a.output/'ingestion_report.json'))

    def test_unverified_reference(self):
        self.ref['kickoff_independently_verified'] = 'False'
        self.write_inputs()
        with self.assertRaisesRegex(ValueError, 'UNVERIFIED_SCHEDULE_REFERENCE'):
            ingest(self.a)

    def test_ambiguous_eastern_time(self):
        self.ref.update(gameday='2026-11-01', gametime_et='01:30')
        self.write_inputs()
        with self.assertRaisesRegex(ValueError, 'AMBIGUOUS_OR_NONEXISTENT_KICKOFF'):
            transform(self.a.reference, self.a.reference_sha256, season=2026)

    def test_duplicate_alias_reference(self):
        self.write_csv(self.a.reference, [self.ref, dict(self.ref, game_id='2026_13_OAK_CLE')])
        with self.assertRaisesRegex(ValueError, 'DUPLICATE_REFERENCE_IDENTITY'):
            transform(self.a.reference, digest(self.a.reference), season=2026)

    def test_module_cli(self):
        args = [sys.executable, '-m', 'gambling.betsheets.nfl.nfelo_ingest']
        for key, value in vars(self.a).items():
            args.extend(['--'+key.replace('_', '-'), str(value)])
        result = subprocess.run(args, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout)['accepted'], 1)


if __name__ == '__main__':
    unittest.main()
