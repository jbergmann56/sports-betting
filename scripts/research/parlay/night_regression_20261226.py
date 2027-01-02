"""Replay six pinned Dec 25-26 research-report fixtures. Synthetic only.

Run from a checkout with --root pointing to the repository root.
Does not change the legacy 158-case runner or certify empirical evidence.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile

DIRECTORY = Path('docs/research/implementations')
SPECS = (
    ('2026-12-25-parlay-snapshot-provenance-2200', '3c5fc5bac6b0474a6fe7086e158089cb71cfabeb', 'python', 8, 'prefix'),
    ('2026-12-25-parlay-snapshot-custody-2300', '68037b208424443ca54f0c60f085f37777084038', 'js', 10, 'node_array'),
    ('2026-12-26-parlay-feature-availability-0000', 'b887f12e94d515f94ede9e49624da3e3c1f6e784', 'js', 13, 'json_count'),
    ('2026-12-26-parlay-joint-coherence-0100', '398ad9fc9bd4a72f28d4d2686dfdd7f59e0767ae', 'js', 13, 'json_checks'),
    ('2026-12-26-parlay-ternary-coherence-0200', '1e32f50e1038ba39b9f469fc4819f849c9d62653', 'python', 13, 'fraction'),
    ('2026-12-26-parlay-incident-tail-0300', 'f8be494c3f1cd11012bece429affcc31fbe47f15', 'python', 12, 'pass_line'),
)


def blob_sha(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def extract(data, language):
    blocks = re.findall(r'^```(\w+)\n([\s\S]*?)^```[ \t]*$', data.decode('utf-8'), re.M)
    if len(blocks) != 1 or blocks[0][0] != language or not blocks[0][1].strip():
        raise ValueError('unexpected code block inventory')
    return blocks[0][1]


def count_output(stdout, mode):
    if mode == 'json_count':
        obj = json.loads(stdout)
        if type(obj['checks']) is not int or not isinstance(obj['results'], list) or obj['checks'] != len(obj['results']):
            raise ValueError('inconsistent count')
        return obj['checks']
    if mode == 'json_checks':
        checks = json.loads(stdout)['checks']
        if not isinstance(checks, list) or not all(isinstance(x, list) and len(x) == 2 and isinstance(x[0], str) and x[1] is True for x in checks):
            raise ValueError('invalid check result')
        if len({x[0] for x in checks}) != len(checks):
            raise ValueError('duplicate check')
        return len(checks)
    if mode == 'node_array':
        matches = re.findall(r'\bpass:\s*(true|false)\b', stdout)
        if not matches or any(x != 'true' for x in matches):
            raise ValueError('invalid pass markers')
        return len(matches)
    pattern = {'prefix': r'^(\d+) \[', 'fraction': r'\bchecks (\d+) / (\d+)\s*$', 'pass_line': r'^PASS (\d+)\s*$'}[mode]
    matches = re.findall(pattern, stdout, re.M)
    if len(matches) != 1:
        raise ValueError('missing or duplicate count marker')
    result = matches[0]
    if isinstance(result, tuple):
        if result[0] != result[1]:
            raise ValueError('partial fraction')
        result = result[0]
    return int(result)


def run_one(root, spec):
    name, pin, language, expected, mode = spec
    row = dict(suite=name, expected=expected, verified_passed=0, status='blocked', reason=None)
    path = root / DIRECTORY / (name + '.md')
    try:
        if any(p.is_symlink() for p in (root / 'docs', root / 'docs/research', root / DIRECTORY, path)) or not path.is_file():
            return dict(row, reason='missing_or_symlink')
        data = path.read_bytes()
        if blob_sha(data) != pin:
            return dict(row, reason='blob_pin_mismatch')
        code = extract(data, language)
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / ('fixture.py' if language == 'python' else 'fixture.cjs')
            target.write_text(code, encoding='utf-8')
            # Isolated interpreter flags prevent PYTHONOPTIMIZE disabling assertions.
            cmd = [sys.executable, '-I', '-B', str(target)] if language == 'python' else ['node', str(target)]
            result = subprocess.run(cmd, cwd=td, capture_output=True, text=True, timeout=120)
        if result.returncode:
            return dict(row, status='failed', reason='nonzero_exit', exit_code=result.returncode)
        count = count_output(result.stdout, mode)
        if count != expected:
            return dict(row, status='failed', reason='count_mismatch', reported=count)
        return dict(row, status='passed', verified_passed=count)
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError, AttributeError) as exc:
        return dict(row, status='error', reason=type(exc).__name__)


def run(root):
    rows = [run_one(root, s) for s in SPECS]
    expected = sum(s[3] for s in SPECS)
    verified = sum(r['verified_passed'] for r in rows)
    return dict(scope='synthetic_only', expected=expected, verified_passed=verified,
                success=verified == expected and all(r['status'] == 'passed' for r in rows), suites=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[3])
    args = parser.parse_args()
    result = run(args.root.resolve())
    print(json.dumps(result, indent=2))
    sys.exit(not result['success'])
