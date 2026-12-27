"""Read-only serialization and declared target-order audit; never imports model code."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

TRAIN = (2015, 2016, 2017, 2018, 2019, 2021, 2022)
TEST = (2023, 2024, 2025)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked(data, expected):
    if digest(data) != expected:
        raise ValueError('Input hash mismatch')
    return data


def crlf_candidate(data):
    # An explicitly labeled candidate, never an implicit source normalization.
    if b'\r' in data:
        raise ValueError('Candidate requires LF-only source bytes')
    return data.replace(b'\n', b'\r\n')


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'), newline='')))


def unique(sequence):
    if len(sequence) != len(set(sequence)):
        raise ValueError('Duplicate target key')
    return sequence


def target_keys(schedules, years):
    keys = []
    for year in years:
        schedule = schedules[year]
        for week in range(8, 17):
            keys.extend((year, week, r['game_id']) for r in schedule if int(r['week']) == week)
    return unique(keys)


def compare(expected, actual):
    unique(expected)
    unique(actual)
    return dict(n=len(actual), membership_equal=set(expected) == set(actual),
                order_equal=expected == actual)


def key_summary(keys):
    return dict(n=len(keys), by_year=dict(sorted(Counter(k[0] for k in keys).items())),
                by_week=dict(sorted(Counter(k[1] for k in keys).items())),
                ordered_keys_sha256=digest(json.dumps(keys, separators=(',', ':')).encode()))


def audit(package, manifest, folder, candidates, daily):
    archive = Path(package).read_bytes()
    checked(archive, '723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5')
    current = Path(manifest).read_bytes()
    with ZipFile(io.BytesIO(archive)) as z:
        old = z.read('data/ncaafb_p6_inputs.json')
        receipt_bytes = z.read('data/p6verified_receipt.json')
        checked(receipt_bytes, '03804f0ae0dc08335a9c24dd9e028ee104aa3f4acd2aebee0ab81f480890f257')
        receipt = json.loads(receipt_bytes)
        checked(old, receipt['inputs']['ncaafb_p6_inputs.json'])
        validation_bytes = checked(z.read('data/p6_validation.csv'), receipt['outputs']['validation.csv'])
    pins = json.loads(old)
    if json.loads(current) != pins or crlf_candidate(current) != old:
        raise ValueError('Manifest mapping or explicit serialization differs')
    inputs = {name: checked((Path(folder) / name).read_bytes(), pin) for name, pin in pins.items()}
    schedules = {year: rows(inputs[f'schedule_{year}.csv']) for year in TRAIN + TEST}
    train, test = target_keys(schedules, TRAIN), target_keys(schedules, TEST)
    if set(train) & set(test):
        raise ValueError('Training/holdout key overlap')
    postseason = {}
    for label, years, sequence, name in [('train', TRAIN, train, 'training.csv'), ('holdout', TEST, test, 'holdout.csv')]:
        finals = rows(inputs[name])
        actual = [(int(r['year']), 16, r['id']) for r in finals]
        expected = [k for k in sequence if k[1] == 16]
        comparison = compare(expected, actual)
        if not comparison['membership_equal']:
            raise ValueError('Unmatched postseason IDs')
        masked = sum(r['away_points'] == '' and r['home_points'] == '' for y in years for r in schedules[y] if int(r['week']) == 16)
        postseason[label] = dict(**comparison, masked_schedule_rows=masked)
    validation = rows(validation_bytes)
    if len(validation) != 3 * len(test) or set(r['market'] for r in validation) != {'Moneyline', 'Spread', 'Total'}:
        raise ValueError('Unexpected validation coverage')
    coverage = {market: compare(test, [(int(r['year']), int(r['week']), r['event']) for r in validation if r['market'] == market]) for market in ('Moneyline', 'Spread', 'Total')}
    if not all(v['order_equal'] for v in coverage.values()):
        raise ValueError('Validation target order differs')
    daily_bytes = checked(Path(daily).read_bytes(), 'f92c28846326bdb0518fad53f6bbaf77eac5250583d38104f748e5f5393c2072')
    daily_pins = json.loads(daily_bytes)['implementation']
    code = []
    for item in json.loads(Path(candidates).read_bytes()):
        data = item['content'].encode()
        name = Path(item['path']).name
        raw_sha, crlf_sha = digest(data), digest(crlf_candidate(data))
        code.append(dict(path=item['path'], commit=item['sha'], lf_sha256=raw_sha, crlf_sha256=crlf_sha,
                         daily_lf_match=raw_sha == daily_pins.get(name), daily_crlf_match=crlf_sha == daily_pins.get(name),
                         historical_lf_match=raw_sha == receipt['inputs'].get(name), historical_crlf_match=crlf_sha == receipt['inputs'].get(name)))
    return dict(scope='Retrospective source identity and declared membership only; no model execution, fitting, probability or performance calculation',
                manifest=dict(lf_bytes=len(current), crlf_bytes=len(old), lf_sha256=digest(current), crlf_sha256=digest(old),
                              archived_crlf_count=old.count(b'\r\n'), explicit_candidate_exact=True, input_hash_matches=len(inputs)),
                code_candidates=code, daily_matched_paths=sorted({r['path'] for r in code if r['daily_crlf_match']}),
                historical_runtime_matches=sum(r['historical_lf_match'] or r['historical_crlf_match'] for r in code),
                training=key_summary(train), holdout=key_summary(test), train_holdout_overlap=0,
                postseason=postseason, validation=dict(rows=len(validation), sha256=digest(validation_bytes), markets=coverage),
                independent_observation_timing_verified=False, original_full_feature_tuples_recovered=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('package', 'manifest', 'folder', 'candidates', 'daily', 'output'):
        p.add_argument('--' + name, required=True)
    a = p.parse_args()
    result = audit(a.package, a.manifest, a.folder, a.candidates, a.daily)
    Path(a.output).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'code_candidates'}, indent=2))
