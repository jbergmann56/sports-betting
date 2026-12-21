"""Read-only research arithmetic replay; accepts original archive/manifest bytes.

No archive code execution, fitting, outcomes, accounts, network or file writes.
"""
import csv
import hashlib
import io
import json
import math
import zipfile

ARCHIVE = '52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65'
MANIFEST = 'ee76fffe3d58fb9e5f259fe77a26e869c2cc2803361cdb1dd96c45daf6332846'
COEFFICIENTS = 'df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771'
OUTPUTS = [('spread_structural','Predicted_Home_Margin',False,1e-9),
           ('total_structural','Predicted_Total',False,1e-9),
           ('moneyline_structural','Structural_Home_WinP',True,1e-12)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def predict(row, model, logistic=False):
    value = float(model['intercept']); imputed = 0
    if not math.isfinite(value):
        raise ValueError('Nonfinite intercept')
    for parameter in model['features']:
        name = parameter['Feature']
        if name not in row:
            raise ValueError('Missing feature')
        raw = str(row[name]).strip()
        if raw.lower() in ('', 'nan', 'none', 'null'):
            feature = float(parameter['Imputer_Median']); imputed += 1
        else:
            feature = float(raw)
        mean, scale, coefficient = (float(parameter[k]) for k in
            ('Scaler_Mean','Scaler_Scale','Coefficient_Standardized'))
        if not all(math.isfinite(v) for v in (feature,mean,scale,coefficient)) or scale <= 0:
            raise ValueError('Invalid numeric input/scale')
        value += coefficient*((feature-mean)/scale)
    if logistic:
        value = 1/(1+math.exp(-value)) if value >= 0 else math.exp(value)/(1+math.exp(value))
    if not math.isfinite(value):
        raise ValueError('Nonfinite prediction')
    return value, imputed


def audit(archive_bytes, manifest_bytes):
    if sha(archive_bytes) != ARCHIVE or sha(manifest_bytes) != MANIFEST:
        raise ValueError('Original input hash mismatch')
    manifest = json.loads(manifest_bytes)
    candidates = manifest['selected_game_manifest']
    if len(candidates) != 17 or len({c['opaque_game_sha256'] for c in candidates}) != 17:
        raise ValueError('Selected cohort mismatch')
    root = 'platform/live_platform/'
    pins, cache, groups = {}, {}, {}
    imputed = 0
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as z:
        coefficients = {}
        for model in ('r3','r4'):
            path = root+'frozen_'+model+'/data/v27_coefficients.json'
            raw = z.read(path)
            if sha(raw) != COEFFICIENTS:
                raise ValueError('Frozen coefficient hash mismatch')
            pins[path] = sha(raw); coefficients[model] = json.loads(raw)['models']
        def read(path):
            if path not in cache:
                raw = z.read(path)
                if sha(raw) != manifest['source_pins'].get(path):
                    raise ValueError('Run source pin mismatch')
                pins[path] = sha(raw)
                cache[path] = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
            return cache[path]
        for c in candidates:
            folder = root+'runs/'+c['batch_id']+'/'
            predictions = read(folder+'PREDICTIONS.csv')
            identity = {(r['date'],r['away'],r['home']) for r in predictions
                        if sha(r['game_key'].encode()) == c['opaque_game_sha256']}
            if len(identity) != 1:
                raise ValueError('Native game identity missing/ambiguous')
            identity = next(iter(identity))
            if identity[0] != c['date']:
                raise ValueError('Selected date mismatch')
            for model in ('r3','r4'):
                path = folder+'frozen_'+model+'/NBA_V27_OCT29_FEATURES.csv'
                if manifest['source_pins'].get(path) != c['frozen_feature_pins'][model]:
                    raise ValueError('Selected feature fingerprint mismatch')
                matches = [r for r in read(path) if (r['Date'],r['Away'],r['Home']) == identity]
                if len(matches) != 1:
                    raise ValueError('Frozen feature identity missing/ambiguous')
                row = matches[0]
                for name, field, logistic, tolerance in OUTPUTS:
                    prediction, count = predict(row, coefficients[model][name], logistic)
                    imputed += count
                    expected = float(row[field])
                    if not math.isfinite(expected):
                        raise ValueError('Invalid saved forecast')
                    delta = abs(prediction-expected)
                    group = groups.setdefault((model,name), [])
                    group.append(delta)
                    if delta > tolerance:
                        raise ValueError('Forecast arithmetic mismatch')
    summaries = []
    for (model,name), deltas in sorted(groups.items()):
        tolerance = next(t for n,_,_,t in OUTPUTS if n == name)
        summaries.append({'model':model,'output':name,'n':len(deltas),
                          'passed':sum(d<=tolerance for d in deltas),
                          'max_absolute_difference':max(deltas),'tolerance':tolerance})
    if sum(g['n'] for g in summaries) != 102 or any(g['n'] != 17 for g in summaries):
        raise ValueError('Unexpected forecast coverage')
    return {'evidence_class':'SAVED_NOVEMBER_FEATURE_TO_FROZEN_FORECAST_ARITHMETIC',
            'archive_sha256':ARCHIVE,'selection_manifest_sha256':MANIFEST,
            'coefficient_sha256':COEFFICIENTS,'candidate_games':17,'model_game_pairs':34,
            'forecast_checks':102,'passed_checks':sum(g['passed'] for g in summaries),
            'imputed_feature_uses':imputed,'unique_verified_source_pins':len(pins),
            'source_pins':pins,'groups':summaries,'passed':True,
            'independent_history_feature_reconstruction':False,
            'new_certified_oos_games':0,'new_error_return_evaluation_games':0}


def validate(archive_bytes, manifest_bytes):
    result = audit(archive_bytes, manifest_bytes)
    if result != audit(archive_bytes, manifest_bytes):
        raise AssertionError('Nonrepeatable arithmetic')
    # Independent hand calculation: 1 + 3*((6-2)/2) = 7.
    toy = {'intercept':1.,'features':[{'Feature':'x','Imputer_Median':4.,
            'Scaler_Mean':2.,'Scaler_Scale':2.,'Coefficient_Standardized':3.}]}
    if predict({'x':'6'},toy) != (7.,0) or predict({'x':''},toy) != (4.,1):
        raise AssertionError('Linear/median test')
    if abs(predict({'x':'6'},toy,True)[0]-1/(1+math.exp(-7))) > 1e-15:
        raise AssertionError('Logistic test')
    negative = 0
    for raw, meta in ((archive_bytes+b'tamper',manifest_bytes),
                      (archive_bytes,manifest_bytes+b' ')):
        try:
            audit(raw,meta)
        except ValueError:
            negative += 1
        else:
            raise AssertionError('Modified evidence accepted')
    for row, scale in (({},2.),({'x':'3'},0.),({'x':'inf'},2.)):
        model = json.loads(json.dumps(toy)); model['features'][0]['Scaler_Scale'] = scale
        try:
            predict(row,model)
        except ValueError:
            negative += 1
        else:
            raise AssertionError('Invalid feature accepted')
    result['tests'] = {'deterministic_repeat':True,'independent_positive_cases':3,
                       'rejected_negative_cases':negative}
    return result
