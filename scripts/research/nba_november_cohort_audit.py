"""Research-only original November archive coverage and source identity audit.

Accept archive bytes; no filesystem, network, outcomes, fitting or scorer runs.
"""
import collections
import csv
import hashlib
import io
import json
import math
import zipfile
from datetime import datetime

PIN = '52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65'
MODELS = {'R3 challenger': 'r3', 'R4 champion': 'r4'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def timestamp(text):
    value = datetime.fromisoformat(text)
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError('Naive timestamp')
    return value


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))


def audit(raw):
    if sha(raw) != PIN:
        raise ValueError('Original archive hash mismatch')
    root = 'platform/live_platform/'
    candidates = collections.defaultdict(list)
    source_pins = {}
    total_rows = excluded_tier = unpaired = paired_contracts = observations = 0
    release_count = 0
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        pins = json.loads(z.read(root+'RELEASE_PINS.json'))
        for name, expected in pins.items():
            if sha(z.read(root+name)) != expected:
                raise ValueError('Release pin mismatch')
            release_count += 1
        folders = sorted(n.rsplit('/',1)[0] for n in z.namelist()
                         if n.startswith(root+'runs/') and n.endswith('/PREDICTIONS.csv'))
        for folder in folders:
            def read(name):
                data = z.read(folder+'/'+name)
                source_pins[folder+'/'+name] = sha(data)
                return data
            manifest = json.loads(read('RUN_MANIFEST.json'))
            receipt = manifest['source_receipt']
            raw_name = root+'receipts/'+receipt['raw_file']
            if sha(z.read(raw_name)) != receipt['sha256']:
                raise ValueError('Receipt mismatch')
            source_pins[raw_name] = receipt['sha256']
            history_raw = read('HISTORY_ASOF.csv'); history = rows(history_raw)
            prediction = rows(read('PREDICTIONS.csv')); total_rows += len(prediction)
            native = rows(read('FEATURES.csv'))
            native_by_key = {r['game_key']:r for r in native}
            frozen = {}
            for model in ('r3','r4'):
                values = rows(read('frozen_'+model+'/NBA_V27_OCT29_FEATURES.csv'))
                frozen[model] = {(r['Date'],r['Away'],r['Home']):r for r in values}
                if len(frozen[model]) != len(values):
                    raise ValueError('Duplicate frozen feature key')
            contracts = collections.defaultdict(dict)
            for p in prediction:
                if p['basis'] != 'Broad':
                    excluded_tier += 1; continue
                if p['model'] not in MODELS:
                    raise ValueError('Unknown native model')
                if p['model'] in contracts[p['contract_id']]:
                    raise ValueError('Duplicate model/contract')
                contracts[p['contract_id']][p['model']] = p
            games = collections.defaultdict(list)
            for pair in contracts.values():
                if set(pair) != set(MODELS):
                    unpaired += len(pair); continue
                paired_contracts += 1
                for p in pair.values():
                    if p['history_sha256'] != sha(history_raw) or p['receipt_sha256'] != receipt['sha256']:
                        raise ValueError('Prediction source link mismatch')
                    if not timestamp(p['quote_received_utc']) <= timestamp(p['scored_utc']) < timestamp(p['start_utc']):
                        raise ValueError('Not recorded pregame')
                    if p['quote_received_utc'] != receipt['received_utc']:
                        raise ValueError('Receipt time mismatch')
                key = pair['R4 champion']['game_key']
                if key != pair['R3 challenger']['game_key']:
                    raise ValueError('Paired game mismatch')
                games[key].append(pair)
            for key, pairs in games.items():
                first = pairs[0]['R4 champion']; day = first['date']
                if any(h['date'] >= day for h in history):
                    raise ValueError('History cutoff failure')
                selection = (timestamp(first['quote_received_utc']),
                             min(timestamp(p['scored_utc']) for pair in pairs for p in pair.values()),
                             manifest['batch_id'])
                for model in MODELS:
                    fields = ('projected_margin','projected_total','structural_home_p')
                    if len({tuple(p[model][f] for f in fields) for p in pairs}) != 1:
                        raise ValueError('Within-game structural inconsistency')
                counts = [sum(h['season']=='2026/2027' and team in (h['away'],h['home']) for h in history)
                          for team in (first['away'],first['home'])]
                identity = (day,first['away'],first['home'])
                if any(identity not in frozen[m] for m in frozen) or key not in native_by_key:
                    raise ValueError('Missing source feature key')
                deltas = {}
                for label,m in MODELS.items():
                    p = pairs[0][label]; f = frozen[m][identity]
                    deltas[m] = {k:abs(float(p[k])-float(f[col])) for k,col in (
                        ('projected_margin','Predicted_Home_Margin'),
                        ('projected_total','Predicted_Total'),
                        ('structural_home_p','Structural_Home_WinP'))}
                    if any(not math.isfinite(v) for v in deltas[m].values()):
                        raise ValueError('Nonfinite forecast')
                versions = {m: pairs[0][label]['feature_version'] for label,m in MODELS.items()}
                candidates[key].append(dict(selection=selection,day=day,counts=counts,
                    contracts=len(pairs),deltas=deltas,versions=versions,
                    batch=manifest['batch_id'],history_last=max(h['date'] for h in history),
                    raw_sha=receipt['sha256'],
                    frozen_feature_pins={m:source_pins[folder+'/frozen_'+m+'/NBA_V27_OCT29_FEATURES.csv'] for m in frozen}))
                observations += 1
    selected = [min(group,key=lambda c:c['selection']) for group in candidates.values()]
    histogram = collections.Counter()
    for c in selected:
        for n in c['counts']:
            histogram['0' if n==0 else '1-10' if n<=10 else '11-20' if n<=20 else '21-25' if n<=25 else '26+'] += 1
    match = {}
    for m in ('r3','r4'):
        match[m] = {k: {'games_within_1e_10':sum(c['deltas'][m][k]<=1e-10 for c in selected),
                       'max_absolute_difference':max(c['deltas'][m][k] for c in selected)}
                    for k in ('projected_margin','projected_total','structural_home_p')}
    return {'archive_sha256':PIN,'release_pins_verified':release_count,
        'batches':len(folders),'prediction_rows':total_rows,'excluded_non_broad_rows':excluded_tier,
        'unpaired_broad_rows':unpaired,'paired_contract_observations':paired_contracts,
        'paired_game_capture_observations':observations,'unique_selected_games':len(selected),
        'repeated_game_captures_removed':observations-len(selected),
        'selected_date_counts':dict(sorted(collections.Counter(c['day'] for c in selected).items())),
        'selected_batch_game_counts':dict(sorted(collections.Counter(c['batch'] for c in selected).items())),
        'team_game_appearances':2*len(selected),'prior_current_season_game_histogram':dict(histogram),
        'minimum_prior_team_games':min(n for c in selected for n in c['counts']),
        'maximum_prior_team_games':max(n for c in selected for n in c['counts']),
        'native_structural_fields_vs_frozen_output':match,
        'selected_feature_versions':{m:sorted({c['versions'][m] for c in selected}) for m in ('r3','r4')},
        'selected_capture_utc_range':[min(c['selection'][0] for c in selected).isoformat(),max(c['selection'][0] for c in selected).isoformat()],
        'history_last_dates':sorted({c['history_last'] for c in selected}),
        'source_pins':source_pins,'selected_game_manifest':[
            {'opaque_game_sha256':sha(key.encode()),'date':c['day'],'batch_id':c['batch'],
             'quote_received_utc':c['selection'][0].isoformat(),'prior_team_game_counts':c['counts'],
             'frozen_feature_pins':c['frozen_feature_pins']}
             for key,group in sorted(candidates.items()) for c in [min(group,key=lambda v:v['selection'])]],
        'new_certified_oos_games':0,'new_error_or_return_evaluation_games':0,
        'evidence_class':'ORIGINAL_ARCHIVE_DEDUPLICATION_AND_IDENTITY_AUDIT','passed':True}
