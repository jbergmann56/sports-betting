"""Read-only, checksum-pinned Dec15 feature replay; no probability scorer or fitting.

Inputs stay external. Extract only the two named original R13 Python members to a
temporary directory. The unchanged feature routine computes ratings/features;
it does not fit or alter any probability-model release.
"""
import argparse
import hashlib
import importlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ARCHIVE_SHA = '01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247'
MEMBERS = {
    'src/sports_platform/contracts.py': '0d3a4efaa53d204713e588830dec704aeccbd327d9c6234c5f22bf8a3d330565',
    'src/sports_platform/models/cfb_features.py': '855ca8bb81c1d119b26d59bfda02564b6d2226ecbd09db22ace5abe4955a5ab4',
}
INPUT_SHAS = {
    'model_compatibility_schedule.csv': 'ba61e2e376501a95657176250b0b93d4dea3e5c46d0ad6f9aabb9f0288fc556b',
    'features.csv': 'ad36c3bb248a68737550b2a353af2669ef07d3019ba6136215690edfa704416d',
    'run_receipt.json': '2549dd996bcd9d69fa8676aff7b1dab505b103fa156605bd256bfd558b1f57a9',
}

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def indexed(frame):
    f = frame.copy()
    f['game_id'] = f.game_id.astype(str)
    if f.game_id.duplicated().any():
        raise ValueError('Duplicate feature game ID')
    return f.set_index('game_id').sort_index()

def compare(expected, actual, tolerance=1e-10):
    e, a = indexed(expected), indexed(actual)
    if not e.index.equals(a.index):
        raise ValueError('Feature population differs')
    if not e[['week', 'a', 'h']].equals(a[['week', 'a', 'h']]):
        raise ValueError('Feature identity differs')
    errors = {}
    for field in ['slope_diff', 'pfpa', 'z']:
        x, y = e[field].to_numpy(float), a[field].to_numpy(float)
        if not np.isfinite(x).all() or not np.isfinite(y).all():
            raise ValueError('Nonfinite feature')
        error = float(np.max(np.abs(x-y)))
        if error > tolerance:
            raise ValueError('Feature mismatch: '+field)
        errors[field] = error
    return errors

def audit(archive, origin):
    origin = Path(origin)
    if digest(archive) != ARCHIVE_SHA:
        raise ValueError('Archive SHA mismatch')
    for name, sha in INPUT_SHAS.items():
        if sha is not None and digest(origin/name) != sha:
            raise ValueError('Original input SHA mismatch: '+name)
    receipt = json.loads((origin/'run_receipt.json').read_text())
    fr = receipt['feature_receipt']
    if (receipt['model_archive_sha256'] != ARCHIVE_SHA or
        receipt['files']['features.csv'] != INPUT_SHAS['features.csv'] or
        fr['source_sha256'] != INPUT_SHAS['model_compatibility_schedule.csv'] or
        fr['week'] != 16 or fr['rows'] != 431 or fr['retrospective'] is not True):
        raise ValueError('Original receipt contract differs')
    with tempfile.TemporaryDirectory() as temp:
        with zipfile.ZipFile(archive) as z:
            for name, sha in MEMBERS.items():
                data = z.read(name)
                if hashlib.sha256(data).hexdigest() != sha:
                    raise ValueError('R13 source member mismatch')
                p = Path(temp)/name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
        # Prevent an existing import from silently selecting another release.
        if any(k == 'sports_platform' or k.startswith('sports_platform.') for k in sys.modules):
            raise ValueError('Run in a fresh Python process; source namespace already loaded')
        sys.path.insert(0, str(Path(temp)/'src'))
        try:
            compute = importlib.import_module('sports_platform.models.cfb_features').compute
            features, replay_receipt = compute(origin/'model_compatibility_schedule.csv',
                fr['week'], fr['cutoff'], fr['source_observed'], retrospective=True)
            try:
                compute(origin/'model_compatibility_schedule.csv', fr['week'],
                    fr['cutoff'], fr['source_observed'], retrospective=False)
            except ValueError as exc:
                strict_rejected = str(exc) == 'Schedule observed after cutoff'
            else:
                strict_rejected = False
        finally:
            sys.path.pop(0)
            for key in list(sys.modules):
                if key == 'sports_platform' or key.startswith('sports_platform.'):
                    del sys.modules[key]
    if replay_receipt != fr or not strict_rejected:
        raise ValueError('Receipt or timing rejection differs')
    expected = pd.read_csv(origin/'features.csv')
    target = features[features.week.eq(16)]
    if len(expected) != 48 or len(target) != 48:
        raise ValueError('Original target count differs')
    errors = compare(expected, target)
    sd = float(features.slope_diff.std(ddof=1))
    implied = target.slope_diff.to_numpy()/sd
    if not np.allclose(implied, target.z.to_numpy(), atol=1e-12, rtol=0):
        raise ValueError('Expanding normalization differs')
    schedule = pd.read_csv(origin/'model_compatibility_schedule.csv')
    targets = schedule[schedule.week.eq(16)]
    if targets.completed.any() or targets[['away_points','home_points']].notna().any().any():
        raise ValueError('Original target outcomes must remain absent')
    return {
        'analysis': 'N19-2b Dec15 original target feature parity',
        'archive_sha256': ARCHIVE_SHA, 'members': MEMBERS,
        'inputs': {name: digest(origin/name) for name in INPUT_SHAS},
        'schedule_rows': len(schedule), 'target_rows': len(target),
        'feature_rows_by_week': {str(k): int(v) for k,v in features.groupby('week').size().items()},
        'compared_numeric_cells': len(target)*3, 'maximum_absolute_error': errors,
        'tolerance': 1e-10, 'expanding_sample_sd': sd,
        'target_ranges': {c: {'min': float(target[c].min()), 'max': float(target[c].max())}
                          for c in ['slope_diff','pfpa','z']},
        'feature_receipt': replay_receipt, 'strict_timing_mode_rejected': strict_rejected,
        'unknown_target_scores': len(targets), 'probability_model_fits': 0,
        'new_performance_games': 0, 'prospective_admissions': 0,
        'limitations': ['Postseason compatibility extrapolation; original feature domain is regular FBS.',
            'Numerical replay does not authenticate earlier possession of source inputs.',
            'No probability scoring, release training chronology certification or outcomes evaluation.'],
        'environment': {'numpy': np.__version__, 'pandas': pd.__version__},
    }

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--archive', required=True)
    p.add_argument('--origin', required=True)
    p.add_argument('--output', required=True)
    a = p.parse_args()
    result = audit(a.archive, a.origin)
    with open(a.output, 'x') as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write('\n')
