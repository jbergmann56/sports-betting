"""Static source/receipt and calibration metadata audit. No model imports or fits."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile


def sha(b):
    return hashlib.sha256(b).hexdigest()


def source_fingerprints(content, daily_pin=None, lock_pin=None, historical_pin=None):
    b = content.encode()
    if b'\r' in b:
        raise ValueError('Expected fetched LF-only candidate')
    a, c = sha(b), sha(b.replace(b'\n', b'\r\n'))
    return dict(lf_sha256=a, crlf_sha256=c, daily_match=c == daily_pin,
                p7_lock_match=c == lock_pin, historical_p6_match=historical_pin in (a, c))


def folds(params, counts):
    result = []
    for target in (2024, 2025, 2026):
        p = params[str(target)]
        years = sorted(y for y in counts if y < target)
        n = sum(counts[y] for y in years)
        if (p['target_year'] != target or p['train_years'] != years or p['games'] != n
                or p['version'] != 'NCAAFB_P7_JOINT_TILT_20261219_V1' or p['production'] != 'NO'):
            raise ValueError('Calibration metadata chronology/identity/count differs')
        result.append(dict(target_year=target, train_years=years, games=n,
                           training_sha256=p['training_sha256'], tuple_hash_reproduced=False))
    return result


def literal_grids(content):
    for item in ast.parse(content).body:
        if isinstance(item, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'GRIDS' for t in item.targets):
            return ast.literal_eval(item.value)
    raise ValueError('Missing literal grid')


def audit(sources_path, package, calibration, daily, fit_result):
    b = Path(package).read_bytes()
    if sha(b) != '723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5':
        raise ValueError('Package differs')
    with ZipFile(package) as z:
        lock_bytes = z.read('data/p7/lock.json')
        lock = json.loads(lock_bytes)
        historical = json.loads(z.read('data/p6verified_receipt.json'))['inputs']
    c = Path(calibration).read_bytes()
    if sha(c) != lock['hashes']['calibration.json']:
        raise ValueError('Calibration differs from P7 lock')
    daily_bytes = Path(daily).read_bytes()
    if sha(daily_bytes) != 'f92c28846326bdb0518fad53f6bbaf77eac5250583d38104f748e5f5393c2072':
        raise ValueError('Daily receipt differs')
    pins = json.loads(daily_bytes)['implementation']
    sources = json.loads(Path(sources_path).read_bytes())
    if {Path(s['path']).name for s in sources} != {'ncaafb_p6_check.py', 'ncaafb_p7.py', 'ncaafb_p7_prices.py', 'ncaafb_p7_forward.py'} or len(sources) != 4:
        raise ValueError('Unexpected candidate scope')
    checks = []
    for s in sources:
        name = Path(s['path']).name
        checks.append(dict(path=s['path'], commit=s['sha'], **source_fingerprints(s['content'], pins.get(name), lock['code'].get(name), historical.get(name))))
    external_bytes = Path(fit_result).read_bytes()
    external = json.loads(external_bytes)
    return dict(night='2026-12-26', item='N26-2c', scope='Static retrospective source and calibration-metadata audit; no fitting/performance replay',
                lock_sha256=sha(lock_bytes), calibration_sha256=sha(c), source_checks=checks,
                p7_lock_matches=sum(r['p7_lock_match'] for r in checks), new_daily_matches=sum(r['daily_match'] for r in checks),
                historical_checker_matches=sum(r['historical_p6_match'] for r in checks),
                declared_folds=folds(json.loads(c), {2023: 415, 2024: 443, 2025: 448}),
                checker_grids=literal_grids(next(s['content'] for s in sources if s['path'].endswith('ncaafb_p6_check.py'))),
                external_fit_lead=dict(sha256=sha(external_bytes), bytes=len(external_bytes), checked=external['checked'],
                                       lock_reference_matches=external['lock'] == sha(lock_bytes), calibration_reference_matches=external['calibration'] == sha(c),
                                       checker_source_sha256=external['source'], locally_replayed=False, findings_adopted=False),
                independent_timing_verified=False, original_p6_runtime_recovered=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('sources', 'package', 'calibration', 'daily', 'fit-result', 'output'):
        p.add_argument('--' + name, required=True)
    a = p.parse_args()
    result = audit(a.sources, a.package, a.calibration, a.daily, a.fit_result)
    Path(a.output).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
