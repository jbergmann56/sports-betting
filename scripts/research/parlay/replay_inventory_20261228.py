"""Research-only replay of pinned synthetic suites; never empirical certification."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path('scripts/research/parlay')
# Exact midnight checkpoint blobs. Existing runners remain untouched.
SPECS = (
    ('legacy_fixtures_contracts', 'unified_regression_20261220.py', '7ce87250c8b123411a6c63f48f446194c20da06d', 158, 'json'),
    ('legacy_orchestration', 'unified_regression_20261220.py', '7ce87250c8b123411a6c63f48f446194c20da06d', 9, 'self'),
    ('night_fixtures', 'night_regression_20261226.py', 'dcca55943157adc8a3421044ac61b7129baeb0e0', 69, 'json'),
    ('night_orchestration', 'test_night_regression_20261226.py', 'd04a563443c1add62d6d3fe83c3f2937e88e8630', 12, 'unit'),
    ('cohort_calendar', 'test_cohort_identity_calendar_20261228.py', 'f964f24db0d1004af8cf9d30dc628cd851d95358', 12, 'unit'),
)
UNIT = '''import importlib.util,json,sys,unittest
from pathlib import Path
p=Path(sys.argv[1]); sys.path.insert(0,str(p.parent))
s=importlib.util.spec_from_file_location(p.stem,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
r=unittest.TextTestRunner(stream=sys.stderr).run(unittest.defaultTestLoader.loadTestsFromModule(m))
print(json.dumps(dict(total=r.testsRun,failed=len(r.errors)+len(r.failures)+len(r.unexpectedSuccesses),skipped=len(r.skipped)+len(r.expectedFailures))))
sys.exit(not r.wasSuccessful())'''


def blob(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def pinned(root, name, expected):
    p = root / SCRIPTS / name
    return (not any(x.is_symlink() for x in (root/'scripts', root/'scripts/research', root/SCRIPTS, p))
            and p.is_file() and blob(p.read_bytes()) == expected)


def verified_count(payload, expected, mode):
    if mode == 'json':
        if (type(payload.get('expected')) is int and payload['expected'] == expected
                and type(payload.get('verified_passed')) is int and payload['verified_passed'] == expected
                and payload.get('scope') == 'synthetic_only' and payload.get('success') is True):
            return expected
    elif all(type(payload.get(k)) is int for k in ('total','failed','skipped')):
        if (payload['total'], payload['failed'], payload['skipped']) == (expected,0,0):
            return expected
    return 0


def replay(root, spec):
    label, name, pin, expected, mode = spec
    row = dict(suite=label, expected=expected, verified_passed=0, status='blocked')
    try:
        if not pinned(root, name, pin):
            return dict(row, reason='missing_or_modified_entrypoint')
        if mode == 'unit' and label == 'night_orchestration' and not pinned(root, SPECS[2][1], SPECS[2][2]):
            return dict(row, reason='missing_or_modified_nightly_dependency')
        p = root / SCRIPTS / name
        if mode == 'json':
            argroot = root / SCRIPTS if label == 'legacy_fixtures_contracts' else root
            args = [str(p), '--root', str(argroot)]
        else:
            args = ['-c', UNIT, str(p)]
        env = {k:v for k,v in os.environ.items() if not k.startswith(('PYTHON','NODE_'))}
        result = subprocess.run([sys.executable,'-I','-B',*args],cwd=p.parent,env=env,
                                capture_output=True,text=True,timeout=1800)
        n = verified_count(json.loads(result.stdout),expected,mode) if result.returncode == 0 else 0
        return dict(row, verified_passed=n, status='passed' if n == expected else 'failed',
                    reason=None if n == expected else 'child_failure_or_count_mismatch')
    except (OSError,ValueError,TypeError,AttributeError,subprocess.TimeoutExpired) as exc:
        return dict(row,status='error',reason=type(exc).__name__)


def run(root):
    rows = [replay(root,s) for s in SPECS]
    expected = sum(s[3] for s in SPECS)
    verified = sum(r['verified_passed'] for r in rows)
    return dict(scope='synthetic_only',expected=expected,verified_passed=verified,
                success=verified==expected and all(r['status']=='passed' for r in rows),suites=rows)


class ReplayTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(sum(s[3] for s in SPECS),260)
        self.assertEqual(len({s[0] for s in SPECS}),5)
    def test_missing_checkout(self):
        with tempfile.TemporaryDirectory() as d:
            r=run(Path(d)); self.assertEqual((r['verified_passed'],r['success']),(0,False))
            self.assertTrue(all(x['status']=='blocked' for x in r['suites']))
    def test_pin(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/SCRIPTS).mkdir(parents=True); p=root/SCRIPTS/'x.py'; p.write_bytes(b'a')
            self.assertTrue(pinned(root,'x.py',blob(b'a')))
            self.assertFalse(pinned(root,'x.py',blob(b'b')))
    def test_json_complete(self):
        self.assertEqual(verified_count(dict(expected=2,verified_passed=2,scope='synthetic_only',success=True),2,'json'),2)
    def test_json_partial(self):
        self.assertEqual(verified_count(dict(expected=2,verified_passed=1,scope='synthetic_only',success=True),2,'json'),0)
    def test_json_boolean_count(self):
        self.assertEqual(verified_count(dict(expected=True,verified_passed=True,scope='synthetic_only',success=True),1,'json'),0)
    def test_unit_skip(self):
        self.assertEqual(verified_count(dict(total=2,failed=0,skipped=1),2,'unit'),0)
    def test_unit_complete(self):
        self.assertEqual(verified_count(dict(total=2,failed=0,skipped=0),2,'unit'),2)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3]); p.add_argument('--self-test',action='store_true'); a=p.parse_args()
    if a.self_test:
        sys.exit(not unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ReplayTests)).wasSuccessful())
    result=run(a.root.resolve()); print(json.dumps(result,indent=2)); sys.exit(not result['success'])
