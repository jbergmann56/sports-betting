"""Research-only independent feature reconstruction for pinned November games.

Uses previously audited research math; never executes frozen scorer code.
"""
import csv
import hashlib
import io
import json
import math
import zipfile
from scripts.research.nba_margin_feature_audit import reconstruct as margin, load_corrections
from scripts.research.nba_rolling_feature_audit import reconstruct as rolling

ARCHIVE = '52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65'
MANIFEST = 'ee76fffe3d58fb9e5f259fe77a26e869c2cc2803361cdb1dd96c45daf6332846'
CORRECTION = '2b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def combine(history, day, away, home, model):
    if any(g['date'] >= day for g in history):
        raise ValueError('History is not strictly prior')
    a, na = margin(history, day, away, home, model)
    b, nb = rolling(history, day, away, home)
    if set(a) & set(b) != {'season_stage'} or a['season_stage'] != b['season_stage'] or na != nb:
        raise ValueError('Independent feature overlap/count mismatch')
    values = {**a, **b}
    if len(values) != 28 or not all(math.isfinite(v) for v in values.values()):
        raise ValueError('Feature schema/nonfinite failure')
    return values, na


def audit(raw, manifest_raw):
    if sha(raw) != ARCHIVE or sha(manifest_raw) != MANIFEST:
        raise ValueError('Original source hash mismatch')
    manifest = json.loads(manifest_raw)
    candidates = manifest['selected_game_manifest']
    if len(candidates) != 17 or len({c['opaque_game_sha256'] for c in candidates}) != 17:
        raise ValueError('Cohort identity mismatch')
    cache, pins, records, control, minimum, overlay_changes = {}, {}, [], [], [], {}
    root = 'platform/live_platform/'
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        correction_path = root+'frozen_r3/data/corrected_historical_master.csv'
        correction_bytes = z.read(correction_path)
        corrections = load_corrections(correction_bytes)
        pins[correction_path] = sha(correction_bytes)
        def read(path):
            if path not in cache:
                source = z.read(path)
                if sha(source) != manifest['source_pins'].get(path):
                    raise ValueError('Selected run source hash mismatch')
                pins[path] = sha(source)
                cache[path] = list(csv.DictReader(io.StringIO(source.decode('utf-8-sig'))))
            return cache[path]
        for c in candidates:
            folder = root+'runs/'+c['batch_id']+'/'
            identity = {(r['date'],r['away'],r['home']) for r in read(folder+'PREDICTIONS.csv')
                        if sha(r['game_key'].encode()) == c['opaque_game_sha256']}
            if len(identity) != 1:
                raise ValueError('Ambiguous game identity')
            day, away, home = next(iter(identity))
            if day != c['date']:
                raise ValueError('Cohort date mismatch')
            history = read(folder+'HISTORY_ASOF.csv')
            if len({h['game_key'] for h in history}) != len(history):
                raise ValueError('Duplicate history key')
            effective, changed = [], 0
            for g in history:
                if g['game_key'] in corrections:
                    a,h = corrections[g['game_key']]
                    changed += (float(g['away_score']),float(g['home_score'])) != (a,h)
                    effective.append(dict(g,away_score=str(a),home_score=str(h)))
                else:
                    effective.append(g)
            overlay_changes[c['batch_id']] = changed
            for model in ('r3','r4'):
                path = folder+'frozen_'+model+'/NBA_V27_OCT29_FEATURES.csv'
                if manifest['source_pins'].get(path) != c['frozen_feature_pins'][model]:
                    raise ValueError('Selected feature fingerprint mismatch')
                matches = [r for r in read(path) if (r['Date'],r['Away'],r['Home']) == (day,away,home)]
                if len(matches) != 1:
                    raise ValueError('Missing/ambiguous frozen feature')
                saved = matches[0]
                rebuilt, n = combine(effective if model=='r3' else history,day,away,home,model)
                minimum.append(n)
                baseline, _ = combine(history,day,away,home,model)
                for name, value in rebuilt.items():
                    target = float(saved[name])
                    if not math.isfinite(target):
                        raise ValueError('Nonfinite saved feature')
                    records.append((model,name,abs(value-target)))
                    control.append((model,name,abs(baseline[name]-target)))
    def summarize(items):
        groups, mismatch = [], {}
        for model in ('r3','r4'):
            values = [v for m,_,v in items if m==model]
            groups.append({'model':model,'checks':len(values),'passed':sum(v<=1e-10 for v in values),
                           'max_absolute_difference':max(values)})
            mismatch[model] = {name:{'failures':sum(v>1e-10 for m,k,v in items if m==model and k==name),
                                    'max_absolute_difference':max(v for m,k,v in items if m==model and k==name)}
                               for name in sorted({k for m,k,v in items if m==model and v>1e-10})}
        return {'checks':len(items),'passed':sum(v<=1e-10 for _,_,v in items),
                'groups':groups,'mismatches':mismatch}
    primary = summarize(records)
    if len(records) != 952:
        raise ValueError('Unexpected feature coverage')
    return {'evidence_class':'INDEPENDENT_NOVEMBER_HISTORY_TO_FEATURE_RECONSTRUCTION',
            'archive_sha256':ARCHIVE,'manifest_sha256':MANIFEST,'correction_master_sha256':CORRECTION,
            'candidate_games':17,'model_game_pairs':34,'distinct_features_per_pair':28,'tolerance':1e-10,
            'minimum_prior_current_season_games':min(minimum),'source_pins':pins,
            'primary_with_frozen_r3_overlay':primary,
            'control_omitting_frozen_r3_overlay':summarize(control),
            'overlay_changed_history_rows_by_batch':overlay_changes,
            'passed':primary['passed']==952,'new_certified_oos_games':0,
            'new_error_return_evaluation_games':0}


def validate(raw, manifest_raw):
    result = audit(raw,manifest_raw)
    if result != audit(raw,manifest_raw):
        raise AssertionError('Nonrepeatable feature result')
    negatives = 0
    for a,b in ((raw+b'changed',manifest_raw),(raw,manifest_raw+b' ')):
        try:
            audit(a,b)
        except ValueError:
            negatives += 1
        else:
            raise AssertionError('Altered source accepted')
    try:
        load_corrections(b'changed')
    except ValueError:
        negatives += 1
    else:
        raise AssertionError('Altered correction source accepted')
    # Ten synthetic games H101-A100, every three days, with no earlier season:
    # cumulative H-A=2; EWMA H-A=2*(1-.9**10); total history mean201.
    from datetime import date,timedelta
    history = [{'game_key':str(i),'date':str(date(2026,10,1)+timedelta(days=3*i)),
                'season':'2026/2027','home':'H','away':'A','home_score':'101','away_score':'100'}
               for i in range(10)]
    positive = 0
    for m in ('r3','r4'):
        f,n = combine(history,'2026-10-31','A','H',m)
        expected = {'cum_margin_diff_home':2.,'ewma_margin_diff_home':2*(1-.9**10),
                    'home_pf5':101.,'away_pf10':100.,'league_avg_total':201.,'season_stage':10.}
        if n != 10 or any(abs(f[k]-v)>1e-10 for k,v in expected.items()):
            raise AssertionError('Analytical combined-state check failed')
        positive += len(expected)
    history[-1] = dict(history[-1],date='2026-10-31')
    try:
        combine(history,'2026-10-31','A','H','r3')
    except ValueError:
        negatives += 1
    else:
        raise AssertionError('Same-day history accepted')
    result['tests'] = {'deterministic_repeat':True,'negative_rejections':negatives,
                       'synthetic_analytical_feature_checks':positive}
    return result
