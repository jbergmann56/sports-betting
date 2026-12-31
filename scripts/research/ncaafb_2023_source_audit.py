"""Audit saved 2023 sources without importing modeldata or fitting a model.

Requires the three original Library downloads at their default paths or CLI paths.
Only whitelisted research fields are emitted. Original files remain unchanged.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

RAW = 'betting_2023.csv'
LAYER = 'NCAAFB_2023_RECONSTRUCTED_GAME_MARKET_LAYER.csv'
SCHEDULE = 'cfb_schedules_2023.txt'
PINS = {
    RAW: 'cfed792e461bc619c466cef8033beb2f37e9b6af7e64f8f26efecfb1d7f93a54',
    LAYER: '36a17667aa8bdc3d5b559836cfe40f1225435fb8abfe901a50ffe1e56414b26a',
    SCHEDULE: '7ffc245da1242fc44c021dae724029074aece78544ba498937cc7703417f0dff',
}
FIELDS = ['Away Odds', 'Home Odds', 'Away Line', 'Over Under', 'Away SRS',
          'Home SRS', 'Away Slope', 'Home Slope', 'Total OFF', 'Away Est Spread',
          'Spread Diff', 'Away Est %', 'Away % Diff', 'Source Game ID']


def game_id(value):
    value = Decimal(value)
    if not value.is_finite() or value <= 0 or value != value.to_integral_value():
        raise ValueError('nonintegral or invalid game ID')
    return str(int(value))


def index(rows, key):
    out = {}
    for row in rows:
        identity = game_id(row[key])
        if identity in out:
            raise ValueError('duplicate game ID')
        out[identity] = row
    return out


def read_pinned(path, pin):
    data = Path(path).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != pin:
        raise ValueError('source hash mismatch')
    return dict(bytes=len(data), sha256=digest,
                rows=list(csv.DictReader(data.decode('utf-8-sig').splitlines())))


def analyze(raw, layer):
    a, b = index(raw, 'game_id'), index(layer, 'Source Game ID')
    matched = set(a) & set(b)
    spread_checked = ou_checked = spread_conflicts = ou_conflicts = 0
    for key in matched:
        x, y = a[key], b[key]
        if x['home_team_spread'] and y['Away Line']:
            spread_checked += 1
            spread_conflicts += Decimal(x['home_team_spread']) != -Decimal(y['Away Line'])
        if x['over_under'] and y['Over Under']:
            ou_checked += 1
            ou_conflicts += Decimal(x['over_under']) != Decimal(y['Over Under'])
    return dict(
        raw_rows=len(raw), raw_unique_ids=len(a), layer_rows=len(layer),
        layer_unique_ids=len(b), matched_ids=len(matched),
        raw_only_ids=sorted(set(a)-set(b)), layer_only_ids=sorted(set(b)-set(a)),
        raw_seasons=dict(Counter(r['season'] for r in raw)),
        layer_years=dict(Counter(r['year'] for r in layer)),
        raw_weeks=dict(Counter(r['week'] for r in raw)),
        layer_weeks=dict(Counter(r['week'] for r in layer)),
        raw_field_nonblank={k: sum(bool(r[k]) for r in raw) for k in
                            ['game_spread', 'over_under', 'home_team_spread', 'odds_source']},
        layer_field_nonblank={k: sum(bool(r[k]) for r in layer) for k in FIELDS},
        raw_odds_sources=dict(Counter(r['odds_source'] for r in raw)),
        layer_market_sources=dict(Counter(r['Market Source'] for r in layer)),
        reconstruction_flags=dict(Counter(r['Reconstructed'] for r in layer)),
        reconstruction_notes=dict(Counter(r['Reconstruction Notes'] for r in layer)),
        divisions=dict(Counter(r['Division Source'] for r in layer)),
        spread_checks=spread_checked, spread_conflicts=spread_conflicts,
        ou_checks=ou_checked, ou_conflicts=ou_conflicts,
        timing_columns_present=[k for k in raw[0] if any(s in k.lower() for s in
                                ['observed', 'capture', 'quote_time', 'execution', 'cutoff'])],
        original_training_receipt_verified=False, modeldata_import_claim=False,
        authority_changed=False)


def add_schedule(out, raw, layer, schedule_file):
    si = index(schedule_file['rows'], 'game_id')
    rawi = index(raw, 'game_id')
    out['schedule'] = {k: v for k, v in schedule_file.items() if k != 'rows'}
    out['schedule'].update(rows=len(si), unique_ids=len(si),
                           raw_ids_in_schedule=sum(k in si for k in rawi))
    safe_fields = ['game_id', 'week', 'season_type', 'home_team', 'away_team',
                   'home_division', 'away_division']
    out['omitted_schedule_records'] = [
        {k: si[e][k] for k in safe_fields} for e in out['raw_only_ids'] if e in si]
    out['raw_to_layer_week_transitions'] = dict(Counter(
        rawi[game_id(d['Source Game ID'])]['week']+'→'+d['week'] for d in layer))
    out['layer_week90_schedule_types'] = dict(Counter(
        si[game_id(d['Source Game ID'])]['season_type'] for d in layer if d['week'] == '90'))
    return out


def run(raw_path, layer_path, schedule_path):
    files = {n: read_pinned(p, PINS[n]) for n, p in
             [(RAW, raw_path), (LAYER, layer_path), (SCHEDULE, schedule_path)]}
    raw, layer = files[RAW]['rows'], files[LAYER]['rows']
    out = add_schedule(analyze(raw, layer), raw, layer, files[SCHEDULE])
    out['files'] = {n: {k: v for k, v in files[n].items() if k != 'rows'} for n in [RAW, LAYER]}
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', default='s2023_originals/Gambling/'+RAW)
    parser.add_argument('--layer', default='s2023_originals/Gambling/'+LAYER)
    parser.add_argument('--schedule', default='s2023_schedule/Gambling/'+SCHEDULE)
    parser.add_argument('--output', default='docs/research/ncaafb/evidence/source_2023_audit_20261231_0500.json')
    args = parser.parse_args()
    result = run(args.raw, args.layer, args.schedule)
    Path(args.output).write_text(json.dumps(result, indent=2)+'\n')
    print('Audited 3 pinned sources; emitted safe aggregate research evidence.')
