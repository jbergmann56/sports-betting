import hashlib
from io import BytesIO
import unittest
from unittest.mock import patch
import zipfile
from nested_source_audit import scan


def make_zip(items):
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, 'w') as z:
        for name, content in items:
            z.writestr(name, content)
    return buffer.getvalue()


def run(items, target=b'synthetic source'):
    with zipfile.ZipFile(BytesIO(make_zip(items))) as z:
        return scan(z, {hashlib.sha256(target).hexdigest()})


class NestedAuditTest(unittest.TestCase):
    def test_nested_bytes_and_duplicate(self):
        child = make_zip([('a.csv', b'synthetic source'), ('b.csv', b'synthetic source')])
        counts, matches = run([('nested.zip', child), ('root.csv', b'synthetic source')])
        self.assertEqual(counts['zip_opened'], 1)
        self.assertEqual(counts['nested_members'], 2)
        self.assertEqual(sum(matches.values()), 2)

    def test_private_subtree_excluded(self):
        child = make_zip([('a.csv', b'synthetic source')])
        counts, matches = run([('account.zip', child), ('nested.zip', make_zip([('secret.csv', b'synthetic source')]))])
        self.assertEqual(counts['excluded'], 2)
        self.assertFalse(matches)

    def test_invalid_zip_counted(self):
        counts, matches = run([('broken.zip', b'not a zip')])
        self.assertEqual(counts['read_error'], 1)
        self.assertFalse(matches)

    def test_depth_bound(self):
        child = make_zip([('inner.zip', make_zip([('a.csv', b'synthetic source')]))])
        with patch('nested_source_audit.MAX_DEPTH', 1):
            counts, matches = run([('outer.zip', child)])
        self.assertEqual(counts['depth_limit'], 1)
        self.assertFalse(matches)

    def test_byte_bound(self):
        with patch('nested_source_audit.MAX_BYTES', 2):
            counts, matches = run([('outer.zip', make_zip([('a.csv', b'synthetic source')]))])
        self.assertEqual(counts['size_limit'], 1)
        self.assertFalse(matches)

    def test_absent_digest_not_matched(self):
        counts, matches = run([('nested.zip', make_zip([('a.csv', b'not source')]))])
        self.assertEqual(counts['nested_members'], 1)
        self.assertFalse(matches)
