"""Audit archived October 23 membership without fitting, scoring or fetching data."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import zipfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows(archive, member):
    return list(csv.DictReader(io.StringIO(archive.read(member).decode('utf-8-sig'))))


def key(row):
    return (int(row['Year']), str(int(row['game_id'])))


def unique(records, label):
    result = {}
    for index, row in enumerate(records):
        k = key(row)
        if k in result:
            raise ValueError(f'{label}: duplicate year/game key {k}')
        result[k] = (index, row)
    return result


def audit_membership(selected, primary, features, legacy_folds):
    """Bind source row indexes and audit preserved probabilities, never emit new p."""
    s = unique(selected, 'selected')
    p = unique(primary, 'primary')
    f = unique(features, 'features')
    expected = {k for k in s if k[0] >= 2023}
    if set(p) != expected:
        raise ValueError('primary membership differs from Year>=2023 selected rows')
    if not set(s) <= set(f):
        raise ValueError('selected game missing from feature archive')
    identity = ['Week', 'Away', 'Home', 'Z', 'Provider', 'Stage', 'AwayLine',
                'Selected', 'Selection', 'Odds', 'Grade']
    for k, (_, r) in p.items():
        original = s[k][1]
        if any(r[x] != original[x] for x in identity):
            raise ValueError(f'primary source-row disagreement {k}')
        if r['Grade'] not in ('W', 'L') or r['Stage'] != 'close':
            raise ValueError(f'unsupported primary grade/stage {k}')
        if float(r['Outcome']) != int(r['Grade'] == 'W'):
            raise ValueError(f'outcome/grade mismatch {k}')
    folds = []
    for year in sorted({k[0] for k in p}):
        train = [k for k in p if k[0] < year]
        test = [k for k in p if k[0] == year]
        wins = sum(p[k][1]['Grade'] == 'W' for k in train)
        # Arithmetic assertion on archived FoldP; no probability is filled/generated.
        expected_p = (25 + wins) / (50 + len(train))
        observed_p = {float(p[k][1]['FoldP']) for k in test}
        if any(not math.isfinite(v) or abs(v-expected_p) > 1e-12 for v in observed_p):
            raise ValueError(f'archived FoldP inconsistent with primary-only prior years {year}')
        folds.append(dict(test_year=year, train_keys=[list(k) for k in train],
                          test_keys=[list(k) for k in test], train_n=len(train),
                          train_w=wins, train_l=len(train)-wins, test_n=len(test),
                          test_w=sum(p[k][1]['Grade']=='W' for k in test),
                          archived_fold_p=sorted(observed_p),
                          same_fold_overlap=len(set(train)&set(test))))
    legacy = []
    for r in legacy_folds:
        year = int(r['Year'])
        earlier = [k for k in s if k[0] < year]
        wins = sum(s[k][1]['Grade']=='W' for k in earlier)
        if (int(r['TrainW']), int(r['TrainL'])) != (wins, len(earlier)-wins):
            raise ValueError('legacy fold count inconsistent with all-season membership')
        if abs(float(r['FrozenP'])-(25+wins)/(50+len(earlier))) > 1e-12:
            raise ValueError('legacy probability count disagreement')
        legacy.append(dict(year=year, train_n=len(earlier), archived_p=float(r['FrozenP'])))
    memberships = []
    for k, (index, r) in s.items():
        memberships.append(dict(year=k[0], game_id=k[1], selected_csv_index0=index,
                                feature_csv_index0=f[k][0],
                                primary_csv_index0=p[k][0] if k in p else None,
                                membership='primary_calibration' if k in p else 'older_sensitivity_only',
                                week=int(r['Week']), grade=r['Grade']))
    cross_fold = []
    for earlier in folds:
        for later in folds:
            if earlier['test_year'] < later['test_year']:
                overlap = set(map(tuple, earlier['test_keys'])) & set(map(tuple, later['train_keys']))
                cross_fold.append(dict(earlier_test_year=earlier['test_year'],
                    later_train_for_year=later['test_year'], overlapping_keys=len(overlap)))
    return dict(feature_rows=len(f), selected_rows=len(s), primary_rows=len(p),
                older_sensitivity_rows=len(s)-len(p),
                excluded_high_z_rows=None,
                membership=memberships, folds=folds, legacy_all_season_folds=legacy,
                cross_fold_test_to_later_training=cross_fold)


def run(directory):
    directory = Path(directory)
    cp = directory/'NCAAFB_CALIBRATION_CLOSURE_20261023.zip'
    vp = directory/'NCAAFB_VALIDATION_SUPPORT.zip'
    cbytes, vbytes = cp.read_bytes(), vp.read_bytes()
    with zipfile.ZipFile(io.BytesIO(cbytes)) as c, zipfile.ZipFile(io.BytesIO(vbytes)) as v:
        if v.read('prior_evidence/'+cp.name) != cbytes:
            raise ValueError('nested original closure differs from recovered closure')
        manifest = json.loads(c.read('SOURCE_HASHES.json'))
        missing, matched = [], []
        for n, digest in manifest.items():
            member = 'audit/'+n
            if member not in c.namelist():
                missing.append(n)
            elif sha(c.read(member)) != digest:
                raise ValueError(f'closure manifest hash mismatch {member}')
            else:
                matched.append(member)
        result = audit_membership(rows(c,'audit/final_selected.csv'),
                                  rows(v,'historical_primary.csv'),
                                  rows(c,'audit/all_final_features.csv'),
                                  rows(c,'audit/final_folds.csv'))
        high = rows(c,'audit/final_market_audit.csv')
        highmap = unique(high,'high-z')
        feature_high = {key(r) for r in rows(c,'audit/all_final_features.csv') if abs(float(r['Z'])) >= 1.243}
        if feature_high != set(highmap):
            raise ValueError('high-z population differs from archived feature values')
        selected_keys = {key(r) for r in rows(c,'audit/final_selected.csv')}
        true_keys = {key(r) for r in high if r['Selected'].lower()=='true'}
        if selected_keys != true_keys:
            raise ValueError('high-z selection membership mismatch')
        result['excluded_high_z_rows'] = len(highmap)-len(selected_keys)
        result['high_z_rows'] = len(highmap)
        result['lower_z_feature_rows'] = result['feature_rows']-len(highmap)
        result['closure_manifest'] = dict(entries=len(manifest),matched=len(matched),missing=missing)
        result['archives'] = {cp.name:dict(sha256=sha(cbytes),bytes=len(cbytes),members=len(c.namelist())),
                               vp.name:dict(sha256=sha(vbytes),bytes=len(vbytes),members=len(v.namelist()))}
        result['member_sha256'] = {n:sha(c.read(n)) for n in ['audit/final_selected.csv',
            'audit/all_final_features.csv','audit/final_folds.csv','audit/final_markets.py',
            'audit/all_seasons.py','audit/replay.py']}
        result['member_sha256'].update({'support/'+n:sha(v.read(n)) for n in ['historical_primary.csv','analyze.py','verification.json','results.json']})
        result['archived_execution_self_report'] = json.loads(v.read('verification.json'))
        result['independent_execution_receipt'] = None
        result['original_august_fit_membership_resolved'] = False
        result['p7_2023_tuple_membership_resolved'] = False
        result['pregame_chronology_certified'] = False
        result['new_probabilities_or_fits'] = 0
        return result


if __name__ == '__main__':
    result = run(sys.argv[1])
    output = Path(sys.argv[2])
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['feature_rows','selected_rows','primary_rows',
        'older_sensitivity_rows','high_z_rows','excluded_high_z_rows','closure_manifest',
        'cross_fold_test_to_later_training']},indent=2))
