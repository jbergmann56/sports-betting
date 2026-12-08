"""Read-only research replay; never execute the archival freeze entry point."""
import ast
import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.stats import norm

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source-dir', type=Path, required=True)
root = parser.parse_args().source_dir
manifest = json.loads((root / 'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json').read_text())
pairs = [('source_frozen_v2', 'source_frozen_v2_sha256'),
         ('source_historical_features', 'source_historical_features_sha256'),
         ('source_params', 'source_params_sha256'), ('output_file', 'output_sha256')]
hashes = {}
for name, expected in pairs:
    actual = hashlib.sha256((root / manifest[name]).read_bytes()).hexdigest()
    if actual != manifest[expected]:
        raise ValueError('HASH_MISMATCH: ' + manifest[name])
    hashes[manifest[name]] = actual

def rows(name):
    with (root / name).open(newline='') as f:
        return list(csv.DictReader(f))

frozen = rows(manifest['source_frozen_v2'])
history = rows(manifest['source_historical_features'])
saved = rows(manifest['output_file'])
params = json.loads((root / manifest['source_params']).read_text())['frozen_key_params']
source_path = root / 'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE.py'
source_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
if source_hash != 'c791542d878414c6826556208b02b8268e09df106d8f389a34843b463038c189':
    raise ValueError('FREEZE_SOURCE_HASH_MISMATCH')
# Only mathematical definitions are compiled: no clock, file writes, or freeze guard.
names = {'mass', 'exact', 'cover', 'center', 'implied', 'profit'}
definitions = [n for n in ast.parse(source_path.read_text()).body
               if isinstance(n, ast.FunctionDef) and n.name in names]
if {n.name for n in definitions} != names:
    raise ValueError('MISSING_MATH_DEFINITION')
ns = dict(np=np, norm=norm, math=math, brentq=brentq, centers={},
          sd=params['sigma'], k3=params['key_3_multiplier'], k7=params['key_7_multiplier'])
exec(compile(ast.Module(body=definitions, type_ignores=[]), str(source_path), 'exec'), ns)
train = [r for r in history if r['cohort'] == 'TRAIN_2018_2022']
margin = np.array([int(float(r['margin'])) for r in train])
diff = np.array([float(r['diff']) for r in train])
mu = np.array([ns['center'](float(r['away_line']), .5) for r in train])
fit = minimize_scalar(lambda b: float(np.mean(-np.log(np.maximum(ns['exact'](margin, mu+b*diff), 1e-15)))),
                      bounds=(-4, 4), method='bounded', options={'xatol': 1e-11})
assert fit.success and len(train) == 762
assert abs(fit.x-manifest['beta']) < 1e-7
by_id = {r['event_id']: r for r in saved}
assert len(frozen) == len(saved) == len(by_id) == 61
assert len({r['EventID'] for r in frozen}) == 61
max_error = 0.
for r in frozen:
    s = by_id[r['EventID']]
    assert s['game_id'] == r['GameID'] and s['away'] == r['Away'] and s['home'] == r['Home']
    line, ao, ho = map(float, (r['AwaySpread'], r['AwaySpreadOdds'], r['HomeSpreadOdds']))
    anchor = ns['implied'](ao) / (ns['implied'](ao)+ns['implied'](ho))
    center = ns['center'](line, anchor)
    probs = ns['cover'](line, center+manifest['beta']*float(r['SlopeDiff']))
    expected = np.array([float(s[k]) for k in ['p_away_cover', 'p_push', 'p_home_cover']])
    max_error = max(max_error, float(np.max(np.abs(probs-expected))))
    assert np.all(probs >= 0) and abs(sum(probs)-1) < 1e-12
    assert np.max(np.abs(probs-expected)) < 1e-10
    for side, ev in [('away', probs[0]*ns['profit'](ao)-probs[2]),
                     ('home', probs[2]*ns['profit'](ho)-probs[0])]:
        assert abs(ev-float(s['shadow_'+side+'_ev'])) < 1e-10
    assert s['freeze_created_utc'] == manifest['freeze_created_utc']
    assert datetime.fromisoformat(s['freeze_created_utc']) < datetime.fromisoformat(s['kickoff_ct'])
    assert datetime.fromisoformat(s['quote_captured_utc']) < datetime.fromisoformat(s['kickoff_ct'])
assert hashes == {manifest[k]: hashlib.sha256((root/manifest[k]).read_bytes()).hexdigest() for k, _ in pairs}
print(json.dumps(dict(hashes=hashes, source_hash=source_hash,
    model_id=manifest['model_id'], training_rows=len(train),
    history_cohorts=dict(Counter(r['cohort'] for r in history)),
    frozen_games=len(saved), spread_sides=2*len(saved),
    replay_max_probability_abs_error=max_error, beta_reproduced=float(fit.x),
    beta_frozen=manifest['beta'], positive_sides=sum(r['shadow_positive_side']!='None' for r in saved),
    integer_lines=sum(float(r['away_spread']).is_integer() for r in saved),
    champion_qualifiers=sum(r['champion_spread_tier_original']!='Pass' for r in saved),
    challenger_qualifiers=sum(r['challenger_spread_tier_original']!='Pass' for r in saved),
    earliest_kickoff=min(r['kickoff_ct'] for r in saved),
    quote_times=sorted(set(r['quote_captured_utc'] for r in saved)),
    training_quote_time_present=sum(bool(r['quote_utc']) for r in train),
    training_feature_time_present=sum(bool(r['score_utc']) for r in train),
    original_sources_unchanged=True), indent=2))
