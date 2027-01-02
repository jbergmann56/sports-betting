"""Pinned, offline parlay research regression runner; never certifies evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

# Counts are the prior reported inventory, not proof of execution.
SUITES = (
    ('test_lineage_archive_audit.py', 5, '12e739272fbebb8dee593cec7569cdc316f09350', ('lineage_archive_audit.py',)),
    ('test_nested_source_audit.py', 6, 'f359f5d0429f4f29da50c9cc402caf1014c87183', ('lineage_archive_audit.py', 'nested_source_audit.py')),
    ('redaction_collision_fixture.py', 3, '84df111937b13899e4b0d53cf6649889a95d4bfa', ()),
    ('prospective_timestamp_fixture.py', 7, 'cbf25ac4b2c1b07cf892bd18fa245d63f3a9bdff', ()),
    ('prospective_manifest_fixture.py', 12, '78617931e3bc456dc5184288ff69d0333ae507c8', ()),
    ('integrated_anchor_fixture.py', 10, '466f3f65074f8f8e9e5f068423f90511147eed46', ('prospective_manifest_fixture.py',)),
    ('evidence_sufficiency_20261219.mjs', 13, '40014689d9023b8554000229658dec8fe3208baa', ()),
    ('exposure_risk_fixture_20261219.mjs', 18, '55ae3a9d26db69328ad19d632f89cc6eb318f824', ()),
    ('offer_consistency_gate_20261219.mjs', 25, '984b9c22d7776ace4ab30566f24a73108b6ea5e5', ()),
    ('proper_score_diagnostics_20261219.mjs', 20, 'fabcc50cb05fea0c8a7ed859e805576ee15d7434', ()),
)
PINS = {n: h for n, _, h, _ in SUITES}
PINS.update({'lineage_archive_audit.py': '1df063fe481f37c6278a97d28762f014cb0e370c',
             'nested_source_audit.py': '1045096e1a8e04839ec14c044451bef5848ae6e6'})
PY_CHILD = '''import json, sys, unittest
s=unittest.defaultTestLoader.loadTestsFromName(sys.argv[1])
r=unittest.TextTestRunner(stream=sys.stderr).run(s)
print(json.dumps(dict(total=r.testsRun,failed=len(r.failures)+len(r.errors)+len(r.unexpectedSuccesses),skipped=len(r.skipped)+len(r.expectedFailures))))
sys.exit(not r.wasSuccessful())'''


def blob(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def parse_node(value):
    if isinstance(value, list):
        names = [x['name'] for x in value if x['passed'] is True]
        if len(names) != len(value) or len(set(names)) != len(names):
            raise ValueError('invalid node case list')
        return len(names)
    count = value.get('passed', value.get('tests'))
    if isinstance(count, list):
        if not all(isinstance(x, str) for x in count) or len(set(count)) != len(count):
            raise ValueError('invalid node test names')
        return len(count)
    if type(count) is not int or count < 0:
        raise ValueError('invalid node count')
    return count


def run_suite(root, spec, pins=PINS):
    name, expected, _, deps = spec
    row = dict(suite=name, expected=expected, executed=0, passed=0, failed=0, skipped=0, status='blocked')
    for part in (name, *deps):
        p = root / part
        if not p.is_file() or p.is_symlink():
            return dict(row, reason='missing_or_symlink:' + part)
        if blob(p.read_bytes()) != pins[part]:
            return dict(row, reason='blob_mismatch:' + part)
    python = name.endswith('.py')
    if not python and not shutil.which('node'):
        return dict(row, reason='missing_node')
    if name in ('prospective_timestamp_fixture.py', 'integrated_anchor_fixture.py') and not shutil.which('openssl'):
        return dict(row, reason='missing_openssl')
    cmd = [sys.executable, '-B', '-c', PY_CHILD, Path(name).stem] if python else ['node', name]
    try:
        p = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return dict(row, status='error', reason='launch_or_timeout')
    try:
        data = json.loads(p.stdout)
        if python:
            n, f, s = (data[k] for k in ('total', 'failed', 'skipped'))
            if any(type(x) is not int or x < 0 for x in (n, f, s)) or f+s > n:
                raise ValueError('invalid unittest summary')
        else:
            n, f, s = parse_node(data), 0, 0
    except (ValueError, TypeError, KeyError, AttributeError):
        return dict(row, status='error', reason='unverified_output', exit_code=p.returncode)
    ok = p.returncode == 0 and n == expected and f == s == 0
    return dict(row, executed=n, passed=n-f-s, failed=f, skipped=s,
                status='passed' if ok else 'failed', exit_code=p.returncode)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    rows = [run_suite(args.root.resolve(), spec) for spec in SUITES]
    print(json.dumps(dict(scope='synthetic_only', suites=rows,
                          totals={k: sum(r[k] for r in rows) for k in ('expected','executed','passed','failed','skipped')},
                          blocked_suites=sum(r['status']=='blocked' for r in rows),
                          error_suites=sum(r['status']=='error' for r in rows)), indent=2))
    return int(any(r['status'] != 'passed' for r in rows))


if __name__ == '__main__':
    sys.exit(main())
