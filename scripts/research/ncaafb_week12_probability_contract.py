"""Research-only projection of immutable Week12 outputs; no scoring or authorization."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

VERSION = 'NCAAFB-W12-PROBABILITY-ADAPTER-v1'
MANIFEST = 'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json'
MANIFEST_SHA = '85a745eb7fc6a7e4975a747b5f0965ac3a24ecaac835e36130327655e99645b8'
SHADOW = 'NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119'
MODELS = (
    ('Shadow V3', 'Key-aware coherent slope', SHADOW, 'SHADOW', None),
    ('Champion V2', 'Spread partial pooling', 'NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028', 'CHAMPION', 'Champion'),
    ('Challenger 1', 'Continuous slope', 'FROZEN-CONTINUOUS-v1-20261023', 'CHALLENGER', 'Challenger'),
    ('Challenger 2', 'Unidentified', None, 'CHALLENGER', None),
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def number(value):
    if isinstance(value, bool):
        raise ValueError('INVALID_NUMBER')
    n = float(value)
    if not math.isfinite(n):
        raise ValueError('NONFINITE_NUMBER')
    return n


def utc(value):
    t = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if t.tzinfo is None:
        raise ValueError('NAIVE_TIMESTAMP')
    return t.astimezone(timezone.utc).isoformat()


def index(rows, key):
    out = {}
    for row in rows:
        k = row[key]
        if not k or k in out:
            raise ValueError('DUPLICATE_OR_EMPTY_ID')
        out[k] = row
    return out


def validate_vector(p):
    if any(not math.isfinite(v) or v < 0 or v > 1 for v in p) or abs(sum(p) - 1) > 1e-10:
        raise ValueError('INVALID_PROBABILITY_VECTOR')


def build_records(frozen_rows, shadow_rows, manifest, hashes):
    frozen, shadow = index(frozen_rows, 'GameID'), index(shadow_rows, 'game_id')
    index(frozen_rows, 'EventID')
    if set(frozen) != set(shadow) or len(frozen) != manifest['frozen_rows']:
        raise ValueError('COHORT_MISMATCH')
    if manifest['model_id'] != SHADOW:
        raise ValueError('MODEL_ID_MISMATCH')
    bundle_hash = digest(json.dumps(hashes, sort_keys=True).encode())
    records = []
    for gid in sorted(frozen, key=lambda k: (utc(frozen[k]['KickoffCT']), k)):
        f, s = frozen[gid], shadow[gid]
        if (s['event_id'], s['away'], s['home']) != (f['EventID'], f['Away'], f['Home']):
            raise ValueError('SOURCE_IDENTITY_MISMATCH')
        if s['model_id'] != SHADOW or utc(s['freeze_created_utc']) != utc(manifest['freeze_created_utc']):
            raise ValueError('RELEASE_MISMATCH')
        start, quote = utc(f['KickoffCT']), utc(f['QuoteCapturedUTC'])
        if quote != utc(s['quote_captured_utc']) or not quote < start:
            raise ValueError('QUOTE_TIME_MISMATCH_OR_LATE')
        if not utc(s['freeze_created_utc']) < start or not utc(f['ModelScoredUTC']) < start:
            raise ValueError('LATE_SCORE')
        raw = [number(s[k]) for k in ('p_away_cover', 'p_push', 'p_home_cover')]
        validate_vector(raw)
        for side in ('AWAY', 'HOME'):
            title, lower = side.title(), side.lower()
            line, price = number(f[title + 'Spread']), number(f[title + 'SpreadOdds'])
            if not (2 * line).is_integer():
                raise ValueError('UNSUPPORTED_SPREAD_GRID')
            if price == 0 or abs(price) < 100:
                raise ValueError('INVALID_AMERICAN_PRICE')
            if line != number(s[lower + '_spread']) or price != number(s[lower + '_spread_odds']):
                raise ValueError('PRICE_OR_LINE_MISMATCH')
            if number(f['AwaySpread']) != -number(f['HomeSpread']):
                raise ValueError('OPPOSITE_LINE_MISMATCH')
            if not line.is_integer() and raw[1] != 0:
                raise ValueError('HALF_LINE_PUSH_CONFLICT')
            quote_id = 'derived:' + digest(json.dumps([f['EventID'], quote, side, line, price]).encode())
            selected = f['HigherSlopeSide'] == title
            for label, family, release, role, prefix in MODELS:
                tier = f[prefix + 'SpreadTier'] if prefix and selected else None
                r = dict(
                    probability_record_id=quote_id + ':' + (release or 'UNIDENTIFIED_CHALLENGER_2'),
                    event_id=gid, bookmaker_event_id=f['EventID'], sport='NCAAFB', market='SPREAD',
                    selection=side, line=line, start_time_utc=start, quote_as_of_utc=quote,
                    score_as_of_utc=utc(s['freeze_created_utc']) if role == 'SHADOW' else utc(f['ModelScoredUTC']) if prefix else None,
                    quote_id=quote_id, quote_id_status='DERIVED_LOCAL_KEY_NOT_NATIVE_MARKET_ID',
                    bookmaker='Bovada', american_price=price,
                    implied_break_even=(-price / (100 - price) if price < 0 else 100 / (100 + price)),
                    line_source='NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv',
                    model_label=label, model_family=family, model_release_id=release, model_role=role,
                    model_identity_status='MISSING_RELEASE_ARTIFACT' if release is None else 'PROVISIONAL_NUMBERED_ALIAS' if label == 'Challenger 1' else 'IDENTIFIED_FROZEN_RELEASE',
                    scorer_version='ARCHIVED_OUTPUT_COPY', adapter_version=VERSION,
                    input_bundle_id='W12-FROZEN:' + bundle_hash, input_hash=bundle_hash,
                    source_hashes=hashes, feature_cutoff_utc=None,
                    declared_feature_cutoff=f['ResearchFreezeFeatureCutoff'],
                    feature_timing_status='DECLARED_CUTOFF_NOT_INDEPENDENTLY_VERIFIED',
                    input_status='HASH_VERIFIED_FEATURE_CUTOFF_UNVERIFIED',
                    p_win=None, p_push=None, p_loss=None, p_win_given_decisive=None,
                    probability_status='UNSUPPORTED', probability_reason='OUTSIDE_ORIGINAL_SELECTED_DOMAIN',
                    eligibility_status='PASS' if tier == 'Pass' else 'LEAN' if tier == 'Lean' else 'BLOCKED',
                    eligibility_reason='ORIGINAL_PASS_RETAINED' if tier == 'Pass' else 'ORIGINAL_LEAN_RETAINED_RESEARCH_ONLY' if tier == 'Lean' else 'RESEARCH_ONLY_NO_OPERATIONAL_AUTHORIZATION',
                    original_tier=tier, original_tier_scope='ORIGINAL_SELECTED_STRATEGY_SIDE' if tier is not None else 'NOT_RECORDED_FOR_THIS_SIDE',
                    original_strategy_tier=f[prefix + 'SpreadTier'] if prefix else None,
                    original_selected_side=f['HigherSlopeSide'] if prefix else None,
                    wager_authorized=False, research_state='EXPLORATORY', approval_state='UNREVIEWED',
                    comparison_cohort_id='W12-FROZEN-61-20261119',
                    settlement_status='UNSETTLED', actual_outcome=None, settled_at_utc=None,
                    settlement_reason='PREGAME_SNAPSHOT_NO_OUTCOME_JOIN',
                )
                if role == 'SHADOW':
                    r.update(zip(('p_win', 'p_push', 'p_loss'), raw if side == 'AWAY' else raw[::-1]))
                    r.update(probability_status='SUPPORTED', probability_reason='ARCHIVED_THREE_WAY_ESTIMATE',
                             original_research_status=s['research_status'])
                elif release is None:
                    r['probability_reason'] = 'MISSING_RELEASE_ARTIFACT'
                elif selected:
                    p = f[prefix + 'SpreadP_Original']
                    if p:
                        if f['FrozenSpreadQualifier'] != '1':
                            raise ValueError('SOURCE_GATE_CONFLICT')
                        p = number(p)
                        if not 0 <= p <= 1:
                            raise ValueError('INVALID_CONDITIONAL_PROBABILITY')
                        r['p_win_given_decisive'] = p
                        if line.is_integer():
                            r['probability_reason'] = 'PUSH_PROBABILITY_UNAVAILABLE'
                        else:
                            r.update(p_win=p, p_push=0.0, p_loss=1 - p,
                                     probability_status='SUPPORTED', probability_reason='DECISIVE_ESTIMATE_HALF_POINT_NO_PUSH')
                if r['probability_status'] == 'SUPPORTED':
                    validate_vector([r[k] for k in ('p_win', 'p_push', 'p_loss')])
                records.append(r)
    ids = [r['probability_record_id'] for r in records]
    if len(ids) != len(set(ids)):
        raise ValueError('DUPLICATE_RECORD_ID')
    return records


def load_sources(root):
    path = root / MANIFEST
    if digest(path.read_bytes()) != MANIFEST_SHA:
        raise ValueError('MANIFEST_HASH_MISMATCH')
    manifest = json.loads(path.read_text())
    hashes = {MANIFEST: MANIFEST_SHA}
    for key, hkey in [('source_frozen_v2', 'source_frozen_v2_sha256'), ('source_historical_features', 'source_historical_features_sha256'), ('source_params', 'source_params_sha256'), ('output_file', 'output_sha256')]:
        name = manifest[key]
        if Path(name).name != name:
            raise ValueError('UNSAFE_SOURCE_PATH')
        actual = digest((root / name).read_bytes())
        if actual != manifest[hkey]:
            raise ValueError('SOURCE_HASH_MISMATCH: ' + name)
        hashes[name] = actual
    def read(name):
        with (root / name).open(newline='') as f:
            return list(csv.DictReader(f))
    return read(manifest['source_frozen_v2']), read(manifest['output_file']), manifest, hashes


def summarize(records):
    return dict(adapter_version=VERSION, games=len({r['event_id'] for r in records}), records=len(records),
                models={label: dict(records=sum(r['model_label'] == label for r in records),
                                    statuses=dict(Counter(r['probability_status'] for r in records if r['model_label'] == label)),
                                    reasons=dict(Counter(r['probability_reason'] for r in records if r['model_label'] == label))) for label, *_ in MODELS},
                eligibility=dict(Counter(r['eligibility_status'] for r in records)),
                feature_cutoff_null=sum(r['feature_cutoff_utc'] is None for r in records),
                authorized_rows=sum(r['wager_authorized'] for r in records),
                outcomes_joined=0, model_authority_changed=False,
                source_hashes=records[0]['source_hashes'] if records else {})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-dir', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    records = build_records(*load_sources(args.source_dir))
    with args.out.open('x') as f:
        for row in records:
            f.write(json.dumps(row, sort_keys=True, allow_nan=False) + '\n')
    print(json.dumps(summarize(records), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
