import json
import unittest
from pathlib import Path
from unittest.mock import patch
import context_revision_audit as a

class RevisionAudit(unittest.TestCase):
    def test_original_bundle_pin_and_increment(self):
        r = a.audit()
        self.assertEqual((r['baseline_matching_bodies'], r['selected_matching_bodies']), (6, 8))
        self.assertEqual(r['selected_bundle_sha256'], 'ca8dd3ebddb4ea6404129527f9d53299deb46cacd5c2b5c2e26ee9de0101d6c5')
        self.assertNotEqual(r['baseline_bundle_sha256'], r['selected_bundle_sha256'])

    def test_originals_unchanged_and_routes_differ(self):
        root = Path('context_originals')
        before = {p: a.digest(p.read_bytes()) for p in (root/'sources').iterdir()}
        r = a.audit()
        self.assertEqual(before, {p: a.digest(p.read_bytes()) for p in before})
        for item in r['recovered'].values():
            self.assertTrue(item['download_is_revision_with_single_s_insertion'])
            self.assertTrue(item['revision_http_at_difference'])

    def test_changed_revision_is_rejected(self):
        meta = json.loads(Path('context_revision_manifest.json').read_text())['utsa']
        receipt = json.loads(Path('context_originals/sources/utsa.json').read_text())
        data = Path('context_originals/utsa_revision_text.html').read_bytes()
        for bad in [b'x'+data[1:], data+b'\n', data.replace(b'http://', b'https://', 1)]:
            with self.subTest(length=len(bad)), self.assertRaises(ValueError):
                a.authenticate('utsa', bad, receipt, meta)

    def test_wrong_file_identity_is_rejected(self):
        meta = json.loads(Path('context_revision_manifest.json').read_text())['utsa']
        receipt = json.loads(Path('context_originals/sources/utsa.json').read_text())
        meta['file_id'] = a.FILES['wm']
        with self.assertRaisesRegex(ValueError, 'identity'):
            a.authenticate('utsa', Path('context_originals/utsa_revision_text.html').read_bytes(), receipt, meta)

    def test_filename_order_and_population_are_material(self):
        x = {'z.html': b'z', 'a.json': b'a'}
        expected = a.digest((a.digest(b'a')+a.digest(b'z')).encode())
        self.assertEqual(a.bundle_digest(x), expected)
        self.assertEqual(a.bundle_digest(dict(reversed(list(x.items())))), expected)
        self.assertNotEqual(a.bundle_digest({'z.html': b'z'}), expected)

    def test_receipt_change_is_rejected(self):
        original = Path.read_bytes
        def altered(path):
            data = original(path)
            if str(path) == 'context_originals/sources/utsa.json':
                receipt = json.loads(data)
                receipt['observed'] = '2026-12-21T00:00:00+00:00'
                return json.dumps(receipt).encode()
            return data
        with patch.object(Path, 'read_bytes', altered), self.assertRaisesRegex(ValueError, 'metadata'):
            a.audit()

if __name__ == '__main__':
    unittest.main()
