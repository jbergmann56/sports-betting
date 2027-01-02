"""Research-only extension to the original 119-case runner inventory."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

SPECS = (
    ('historical_quote_record_join_20261220.mjs', 9, '9b721d369d789440064a5b95a340db43f0aef8db'),
    ('paired_score_duplicate_blocks_20261220.mjs', 15, '79f44c4d7c110e57eaa204d25aa3096121c3d965'),
)


def verified_count(value, expected):
    if isinstance(value, list):
        if not all(isinstance(x, dict) and x.get('pass') is True for x in value):
            raise ValueError('failed or malformed case')
        names = [x.get('name') for x in value]
    elif isinstance(value, dict):
        names = value.get('names')
        if not isinstance(names, list) or type(value.get('tests')) is not int or value['tests'] != len(names):
            raise ValueError('invalid reported count')
    else:
        raise ValueError('unknown output')
    if not all(isinstance(n, str) and n.strip() for n in names) or len(set(names)) != len(names) or len(names) != expected:
        raise ValueError('invalid names or expected count')
    return len(names)


def run(root, spec):
    name, expected, pin = spec
    result = dict(suite=name, expected=expected, verified_passed=0, status='blocked')
    path = root / name
    if path.is_symlink() or not path.is_file():
        return dict(result, reason='missing_or_symlink')
    data = path.read_bytes()
    if hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest() != pin:
        return dict(result, reason='blob_mismatch')
    try:
        p = subprocess.run(['node', name], cwd=root, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return dict(result, status='error', reason='launch_or_timeout')
    if p.returncode:
        return dict(result, status='failed', reason='nonzero_exit', exit_code=p.returncode)
    try:
        count = verified_count(json.loads(p.stdout), expected)
    except (ValueError, TypeError):
        return dict(result, status='error', reason='unverified_output')
    return dict(result, status='passed', verified_passed=count)


class OutputTests(unittest.TestCase):
    def test_case_list(self):
        self.assertEqual(verified_count([{'name':'a','pass':True}], 1), 1)
    def test_named_summary(self):
        self.assertEqual(verified_count({'tests':1,'names':['a']}, 1), 1)
    def test_false_case(self):
        with self.assertRaises(ValueError):
            verified_count([{'name':'a','pass':False}], 1)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            verified_count({'tests':2,'names':['a','a']}, 2)
    def test_reported_count_mismatch(self):
        with self.assertRaises(ValueError):
            verified_count({'tests':2,'names':['a']}, 1)
    def test_expected_count_mismatch(self):
        with self.assertRaises(ValueError):
            verified_count([{'name':'a','pass':True}], 2)
    def test_blank_name(self):
        with self.assertRaises(ValueError):
            verified_count({'tests':1,'names':[' ']}, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    cases = unittest.TextTestRunner(stream=sys.stderr).run(unittest.defaultTestLoader.loadTestsFromTestCase(OutputTests))
    rows = [run(args.root.resolve(), spec) for spec in SPECS]
    print(json.dumps(dict(scope='synthetic_only', suites=rows, adapter_cases=cases.testsRun,
                          adapter_passed=cases.testsRun-len(cases.errors)-len(cases.failures),
                          verified_passed=sum(r['verified_passed'] for r in rows)), indent=2))
    return int(not cases.wasSuccessful() or any(r['status'] != 'passed' for r in rows))


if __name__ == '__main__':
    sys.exit(main())
