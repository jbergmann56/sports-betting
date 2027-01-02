"""Research-only orchestration of pinned parlay regressions; never certifies empirical evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PINS = {
    'research_regression_runner.py': '5f48e91afb9a591ee0d0301fbbf7f8cf6d7c6b8f',
    'regression_extension_20261220.py': '7ef84b5c7f9b53a5143ec9a6e66a17dce40e81c8',
    'test_research_regression_runner.py': '4e2ab769a08c06c8a65a31e1e6f78d11527506fa',
}
ORIGINAL = dict(zip(('test_lineage_archive_audit.py', 'test_nested_source_audit.py',
    'redaction_collision_fixture.py', 'prospective_timestamp_fixture.py',
    'prospective_manifest_fixture.py', 'integrated_anchor_fixture.py',
    'evidence_sufficiency_20261219.mjs', 'exposure_risk_fixture_20261219.mjs',
    'offer_consistency_gate_20261219.mjs', 'proper_score_diagnostics_20261219.mjs'),
    (5, 6, 3, 7, 12, 10, 13, 18, 25, 20)))
EXTENSION = {'historical_quote_record_join_20261220.mjs': 9,
             'paired_score_duplicate_blocks_20261220.mjs': 15}
# Each contract suite runs once, separately from fixture assertions.
CONTRACTS = {'test_research_regression_runner.py': 8, 'regression_extension_20261220.py': 7}
CHILD = '''import json,sys,unittest
r=unittest.TextTestRunner(stream=sys.stderr).run(unittest.defaultTestLoader.loadTestsFromName(sys.argv[1]))
print(json.dumps(dict(total=r.testsRun,failed=len(r.errors)+len(r.failures)+len(r.unexpectedSuccesses),skipped=len(r.skipped)+len(r.expectedFailures))))
sys.exit(not r.wasSuccessful())'''


def pinned(root, name):
    p = root / name
    if p.is_symlink() or not p.is_file():
        return False
    data = p.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest() == PINS[name]


def blank(name, expected, status='blocked', reason='missing_or_modified_runner'):
    return dict(suite=name, expected=expected, verified_passed=0, status=status, reason=reason)


def rows_for(payload, inventory, extension=False):
    rows = payload['suites']
    if not isinstance(rows, list) or len(rows) != len(inventory):
        raise ValueError('wrong suite count')
    seen = set()
    result = []
    for r in rows:
        name = r['suite']
        if name in seen or name not in inventory or type(r['expected']) is not int or r['expected'] != inventory[name]:
            raise ValueError('suite identity/count mismatch')
        seen.add(name)
        n = r['verified_passed' if extension else 'passed']
        status = r['status']
        if type(n) is not int or not 0 <= n <= inventory[name] or status not in ('passed','failed','blocked','error'):
            raise ValueError('invalid suite status/count')
        if status == 'passed' and (n != inventory[name] or (not extension and (r['executed'] != n or r['failed'] != 0 or r['skipped'] != 0))):
            raise ValueError('inconsistent passing suite')
        result.append(dict(suite=name, expected=inventory[name], verified_passed=n if status == 'passed' else 0,
                           status=status, reason=r.get('reason')))
    return result


def launch(root, args):
    p = subprocess.run([sys.executable, '-B', *args], cwd=root, capture_output=True, text=True, timeout=1500)
    return p.returncode, json.loads(p.stdout)


def run_group(root, runner, inventory, extension=False):
    if not pinned(root, runner):
        return [blank(n,k) for n,k in inventory.items()]
    try:
        args = [runner, '--root', str(root)]
        if extension:
            # Invoke only fixture suites; contract tests run separately once.
            args = ['-c', 'import json,sys; from pathlib import Path; import regression_extension_20261220 as e; rows=[e.run(Path.cwd(),s) for s in e.SPECS]; print(json.dumps(dict(suites=rows))); sys.exit(any(r[\'status\']!=\'passed\' for r in rows))']
        rc, payload = launch(root, args)
        rows = rows_for(payload, inventory, extension)
        if rc != 0 and all(r['status'] == 'passed' for r in rows):
            raise ValueError('nonzero child exit despite all passing rows')
        return rows
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError, AttributeError):
        return [blank(n,k,'error','invalid_or_unavailable_child_result') for n,k in inventory.items()]


def contract(root, name, expected):
    deps = (name, 'research_regression_runner.py') if name.startswith('test_') else (name,)
    if not all(pinned(root, n) for n in deps):
        return blank(name, expected)
    try:
        rc, data = launch(root, ['-c', CHILD, Path(name).stem])
        values = [data[k] for k in ('total','failed','skipped')]
        if any(type(v) is not int or v < 0 for v in values) or sum(values[1:]) > values[0]:
            raise ValueError('invalid contract summary')
        ok = rc == 0 and values == [expected,0,0]
        return dict(blank(name,expected,'passed' if ok else 'failed',None if ok else 'contract_count_or_failure'),
                    verified_passed=expected if ok else 0, executed=values[0], failed=values[1], skipped=values[2])
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError, AttributeError):
        return blank(name,expected,'error','invalid_or_unavailable_child_result')


def summarize(rows):
    inventory = ORIGINAL | EXTENSION | CONTRACTS
    if len(rows) != len(inventory) or {r['suite']: r['expected'] for r in rows} != inventory:
        raise ValueError('unified inventory mismatch')
    counts = {s: sum(r['expected'] for r in rows if r['status']==s) for s in ('passed','failed','blocked','error')}
    verified = sum(r['verified_passed'] for r in rows)
    return dict(scope='synthetic_only', expected=sum(inventory.values()), verified_passed=verified,
                passed_suite_cases=counts['passed'], failed_suite_cases=counts['failed'],
                blocked_suite_cases=counts['blocked'], error_suite_cases=counts['error'],
                success=verified==sum(inventory.values()) and counts['passed']==verified, suites=rows)


def run(root):
    return summarize(run_group(root,'research_regression_runner.py',ORIGINAL) +
                     run_group(root,'regression_extension_20261220.py',EXTENSION,True) +
                     [contract(root,n,k) for n,k in CONTRACTS.items()])


class OrchestrationTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual((sum(ORIGINAL.values()),sum(EXTENSION.values()),sum(CONTRACTS.values())),(119,24,15))
    def test_missing_root(self):
        with tempfile.TemporaryDirectory() as d:
            r=run(Path(d)); self.assertEqual((r['expected'],r['verified_passed'],r['blocked_suite_cases'],r['success']),(158,0,158,False))
    def test_modified_runner(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/'research_regression_runner.py').write_text('raise RuntimeError()')
            self.assertTrue(all(r['status']=='blocked' for r in run_group(p,'research_regression_runner.py',ORIGINAL)))
    def test_valid_original(self):
        r=dict(suite='a',expected=1,passed=1,executed=1,failed=0,skipped=0,status='passed')
        self.assertEqual(rows_for({'suites':[r]},{'a':1})[0]['verified_passed'],1)
    def test_skipped_original(self):
        r=dict(suite='a',expected=1,passed=1,executed=1,failed=0,skipped=1,status='passed')
        with self.assertRaises(ValueError): rows_for({'suites':[r]},{'a':1})
    def test_duplicate(self):
        r=dict(suite='a',expected=1,verified_passed=1,status='passed')
        with self.assertRaises(ValueError): rows_for({'suites':[r,r]},{'a':1,'b':1},True)
    def test_partial_not_credited(self):
        r=dict(suite='a',expected=2,verified_passed=1,status='failed')
        self.assertEqual(rows_for({'suites':[r]},{'a':2},True)[0]['verified_passed'],0)
    def test_full_summary(self):
        rows=[dict(suite=n,expected=k,verified_passed=k,status='passed') for n,k in (ORIGINAL|EXTENSION|CONTRACTS).items()]
        self.assertTrue(summarize(rows)['success'])
    def test_blocked_summary(self):
        rows=[dict(suite=n,expected=k,verified_passed=k,status='passed') for n,k in (ORIGINAL|EXTENSION|CONTRACTS).items()]
        rows[0]=blank(rows[0]['suite'],rows[0]['expected'])
        r=summarize(rows); self.assertEqual((r['verified_passed'],r['success']),(153,False))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    if args.self_test:
        sys.exit(not unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(OrchestrationTests)).wasSuccessful())
    result=run(args.root.resolve())
    print(json.dumps(result,indent=2))
    sys.exit(not result['success'])
