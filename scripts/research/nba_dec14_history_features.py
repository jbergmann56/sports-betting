"""Read-only December14 history-to-feature reconstruction, research only."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile
from scripts.research.nba_november_history_features import combine
from scripts.research.nba_margin_feature_audit import load_corrections

SOURCE = '70b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95'
ARCHIVE = '52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65'
DEPENDENCIES = {
    'nba_november_history_features.py': 'e10240935681f7b800235ac2a8df14c7d8777a8e304cd08d5c06449269bf7af1',
    'nba_margin_feature_audit.py': '5ca1ddb3a9ed29f5a9d03a776eeccde2862c38245c65f91c232c42cbe3c28d56',
    'nba_rolling_feature_audit.py': '539a664ab0b5fa16a0247206e9feda129ccc6f38e3f1a4bda71cfdeb4da303ce',
}
FILES = {'history.csv', 'features_r3.csv', 'features_r4.csv'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def table(raw):
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))


def identity(row):
    return sha(json.dumps(tuple(row[k] for k in ('Date', 'Away', 'Home')),
                          separators=(',', ':')).encode())


def check_history(history, day):
    if not history or len({r['game_key'] for r in history}) != len(history):
        raise ValueError('Empty or duplicate history')
    if any(r['date'] >= day for r in history):
        raise ValueError('History cutoff violation')
    if any(not math.isfinite(float(r[k])) for r in history for k in ('away_score', 'home_score')):
        raise ValueError('Nonfinite history score')


def feature_rows(rows, ids):
    mapped = {identity(r): r for r in rows}
    if len(rows) != len(mapped) or set(mapped) != ids:
        raise ValueError('Saved feature population mismatch')
    schemas = [{k[2:] for k in r if k.startswith('f_')} for r in rows]
    if any(len(s) != 28 or s != schemas[0] for s in schemas):
        raise ValueError('Saved feature schema mismatch')
    if any(not math.isfinite(float(r['f_'+k])) for r in rows for k in schemas[0]):
        raise ValueError('Nonfinite saved feature')
    return mapped


def summarize(records):
    groups, mismatches = [], {}
    for model in ('r3', 'r4'):
        rr = [(k, d) for m, k, d in records if m == model]
        groups.append({'model': model, 'checks': len(rr), 'passed': sum(d <= 1e-10 for _, d in rr),
                       'max_absolute_difference': max(d for _, d in rr)})
        mismatches[model] = {k: {'failures': sum(d > 1e-10 for n, d in rr if n == k),
                               'max_absolute_difference': max(d for n, d in rr if n == k)}
                             for k in sorted({k for k, d in rr if d > 1e-10})}
    return {'checks': len(records), 'passed': sum(d <= 1e-10 for _, _, d in records),
            'groups': groups, 'mismatches': mismatches}


def audit(files, source_raw, archive_raw):
    if set(files) != FILES or sha(source_raw) != SOURCE or sha(archive_raw) != ARCHIVE:
        raise ValueError('Original source/whitelist mismatch')
    for name, expected in DEPENDENCIES.items():
        if sha(Path(__file__).with_name(name).read_bytes()) != expected:
            raise ValueError('Research dependency mismatch')
    source = json.loads(source_raw)
    for name, raw in files.items():
        if sha(raw) != source['source_sha256'][name]:
            raise ValueError('Original input hash mismatch')
    candidates = source['candidates']
    ids = {c['candidate_sha256'] for c in candidates}
    if len(candidates) != 11 or len(ids) != 11 or {c['game_date'] for c in candidates} != {'2026-12-14'}:
        raise ValueError('Fixed cohort mismatch')
    history = table(files['history.csv'])
    check_history(history, '2026-12-14')
    with zipfile.ZipFile(io.BytesIO(archive_raw)) as z:
        raw = z.read('platform/live_platform/frozen_r3/data/corrected_historical_master.csv')
    corrections = load_corrections(raw)
    effective, changed, matched = [], 0, 0
    for g in history:
        if g['game_key'] in corrections:
            a, h = corrections[g['game_key']]
            changed += (float(g['away_score']), float(g['home_score'])) != (a, h)
            matched += 1
            effective.append(dict(g, away_score=str(a), home_score=str(h)))
        else:
            effective.append(g)
    records, control, minimum = [], [], []
    for model in ('r3', 'r4'):
        saved = feature_rows(table(files['features_'+model+'.csv']), ids)
        for cid in sorted(ids):
            row = saved[cid]
            if row['Date'] != '2026-12-14':
                raise ValueError('Feature date mismatch')
            rebuilt, n = combine(effective if model == 'r3' else history,
                                 row['Date'], row['Away'], row['Home'], model)
            baseline, _ = combine(history, row['Date'], row['Away'], row['Home'], model)
            if set(rebuilt) != {k[2:] for k in row if k.startswith('f_')}:
                raise ValueError('Rebuilt feature schema mismatch')
            minimum.append(n)
            for k, value in rebuilt.items():
                target = float(row['f_'+k])
                records.append((model, k, abs(value-target)))
                control.append((model, k, abs(baseline[k]-target)))
    primary = summarize(records)
    if len(records) != 616:
        raise ValueError('Unexpected coverage')
    return {'evidence_class': 'DEC14_INDEPENDENT_HISTORY_TO_FEATURE_RECONSTRUCTION',
            'source_manifest_sha256': SOURCE, 'archive_sha256': ARCHIVE,
            'correction_master_sha256': sha(raw), 'research_dependency_sha256': DEPENDENCIES,
            'source_sha256': {k: sha(v) for k, v in files.items()},
            'candidate_games': 11, 'model_game_pairs': 22, 'features_per_pair': 28,
            'history_rows': len(history), 'history_first': min(g['date'] for g in history),
            'history_last': max(g['date'] for g in history),
            'minimum_prior_current_season_games': min(minimum),
            'correction_keys_matched': matched, 'correction_history_rows_changed': changed,
            'tolerance': 1e-10, 'primary_with_frozen_r3_overlay': primary,
            'control_omitting_frozen_r3_overlay': summarize(control),
            'passed': primary['passed'] == 616, 'new_certified_oos_games': 0,
            'new_error_return_evaluation_games': 0}


def validate(files, source_raw, archive_raw):
    result = audit(files, source_raw, archive_raw)
    assert result == audit(files, source_raw, archive_raw)
    negatives = 0
    def rejects(fn):
        nonlocal negatives
        try:
            fn()
        except ValueError:
            negatives += 1
        else:
            raise AssertionError('Invalid evidence accepted')
    rejects(lambda: audit(files, source_raw+b' ', archive_raw))
    rejects(lambda: audit(files, source_raw, archive_raw+b' '))
    for name in sorted(FILES):
        rejects(lambda name=name: audit(dict(files, **{name: files[name]+b' '}), source_raw, archive_raw))
    rejects(lambda: audit({}, source_raw, archive_raw))
    rejects(lambda: load_corrections(b'altered'))
    rows = table(files['features_r3.csv'])
    ids = {identity(r) for r in rows}
    rejects(lambda: feature_rows(rows[:-1], ids))
    rejects(lambda: feature_rows(rows+[rows[0]], ids))
    bad = [dict(r) for r in rows]
    del bad[0]['f_home_rest']
    rejects(lambda: feature_rows(bad, ids))
    bad = [dict(r) for r in rows]
    bad[0]['f_home_rest'] = 'nan'
    rejects(lambda: feature_rows(bad, ids))
    hist = table(files['history.csv'])
    rejects(lambda: check_history(hist+[hist[0]], '2026-12-14'))
    for day in ('2026-12-14', '2026-12-15'):
        rejects(lambda day=day: check_history([dict(hist[0], date=day)], '2026-12-14'))
    rejects(lambda: check_history([dict(hist[0], home_score='inf')], '2026-12-14'))
    from datetime import date, timedelta
    synthetic = [dict(game_key=str(i), date=str(date(2026,10,1)+timedelta(days=3*i)),
                      season='2026/2027', home='H', away='A', home_score='101', away_score='100')
                 for i in range(10)]
    expected = {'cum_margin_diff_home': 2., 'ewma_margin_diff_home': 2*(1-.9**10),
                'home_pf5': 101., 'away_pf10': 100., 'league_avg_total': 201., 'season_stage': 10.}
    positives = 0
    for model in ('r3', 'r4'):
        f, n = combine(synthetic, '2026-10-31', 'A', 'H', model)
        assert n == 10 and all(abs(f[k]-v) <= 1e-10 for k,v in expected.items())
        positives += len(expected)
    rejects(lambda: combine(synthetic+[dict(synthetic[-1], game_key='collision')],
                            '2026-10-31', 'A', 'H', 'r3'))
    result['tests'] = {'deterministic_repeat': True, 'negative_rejections': negatives,
                       'synthetic_analytical_feature_checks': positives}
    return result

