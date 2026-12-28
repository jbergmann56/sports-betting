import copy
import hashlib
import unittest
from n27_provider_revision_audit import assess_file, clock

class ProviderRevisionTests(unittest.TestCase):
    def setUp(self):
        self.body = b'{"frozen": true}\n'
        self.pin = hashlib.sha256(self.body).hexdigest()
        self.row = dict(label='fixture', file_id='fixture-id', current_metadata=dict(
            sha256_checksum=self.pin, md5_checksum=hashlib.md5(self.body).hexdigest(),
            size=str(len(self.body)), mime_type='application/json',
            created_time='2026-12-20T04:00:00Z', modified_time='2026-12-20T04:00:00.001Z'),
            revision_list=dict(currentRevisionId='r1', previousRevisionId=None, revisions=[dict(
                id='r1', size=str(len(self.body)), mimeType='application/json',
                modifiedTime='2026-12-20T04:00:00.001Z', keepForever=False)]),
            revision_fetch=dict(is_error=True, error_code='INVALID_ARGUMENT', message='unsupported MIME'))

    def test_current_identity_and_revision_metadata_do_not_certify_history(self):
        r = assess_file(self.row, self.body, self.pin)
        self.assertTrue(r['current_provider_checksums_match'])
        self.assertFalse(r['historical_revision_hash_bound'])
        self.assertFalse(r['independent_pregame_possession_verified'])

    def test_current_checksum_size_or_known_pin_conflicts_rejected(self):
        for key, value in [('sha256_checksum','bad'), ('md5_checksum','bad'), ('size','1')]:
            with self.subTest(key=key):
                r = copy.deepcopy(self.row); r['current_metadata'][key] = value
                with self.assertRaises(ValueError): assess_file(r, self.body, self.pin)
        with self.assertRaises(ValueError): assess_file(self.row, self.body, 'bad')

    def test_revision_identity_size_and_clock_conflicts_rejected(self):
        for change in ['missing', 'duplicate', 'size', 'time']:
            with self.subTest(change=change):
                r = copy.deepcopy(self.row); l = r['revision_list']
                if change == 'missing': l['currentRevisionId'] = 'unknown'
                elif change == 'duplicate': l['revisions'] *= 2
                elif change == 'size': l['revisions'][0]['size'] = '1'
                else: l['revisions'][0]['modifiedTime'] = '2026-12-21T04:00:00Z'
                with self.assertRaises(ValueError): assess_file(r, self.body, self.pin)

    def test_unexpected_revision_success_requires_review_and_naive_clock_rejected(self):
        r = copy.deepcopy(self.row); r['revision_fetch']['is_error'] = False
        with self.assertRaises(ValueError): assess_file(r, self.body, self.pin)
        with self.assertRaises(ValueError): clock('2026-12-20T04:00:00')
        self.assertEqual(clock('2026-12-20T04:00:00Z'), clock('2026-12-19T22:00:00-06:00'))

if __name__ == '__main__': unittest.main()
