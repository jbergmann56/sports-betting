"""Project saved Week12 shared ML/totals outputs; never run or refit a scorer."""
import argparse
import csv
import io
import json
import zipfile
from collections import Counter
from pathlib import Path
from ncaafb_week12_probability_contract import digest, number, utc, index, validate_vector, load_sources

VERSION = 'NCAAFB-W12-SHARED-COMPONENT-ADAPTER-v1'
ARCHIVE = 'GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip'
ARCHIVE_SHA = 'd48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf'
PREFIX = 'NCAAFB_20261117_134423Z_WEEK12_RESEARCH/'
COMPONENTS = {
    'Moneyline': ('Shared W8+ ML', 'EXISTING-W8PLUS-ML-UNCHANGED', 'SHARED-ML-COMPONENT; no distinct ML challenger adopted', ('Away', 'Home')),
    'Total': ('Existing OU research', 'EXISTING-OU-RESEARCH-UNCHANGED', 'SHARED-OU-RESEARCH; no distinct current total challenger adopted', ('Over', 'Under')),
}


def project(frozen_rows, side_rows, strategy_rows, quote_rows, metadata, srs, hashes):
    frozen = index(frozen_rows, 'GameID')
    index(frozen_rows, 'EventID')
    strategies = {}
    for r in strategy_rows:
        k = (r['GameID'], r['Market'])
        if k in strategies:
            raise ValueError('DUPLICATE_STRATEGY')
        strategies[k] = r
    quotes = index(quote_rows, 'EventID')
    sides = {}
    event_to_game = {r['EventID']: gid for gid, r in frozen.items()}
    for r in side_rows:
        if r['market'] not in COMPONENTS or r['event_id'] not in event_to_game:
            continue
        k = (event_to_game[r['event_id']], r['market'], r['selection_side'], r['model_role'])
        if k in sides:
            raise ValueError('DUPLICATE_SIDE_ROLE')
        sides[k] = r
    if len(sides) != len(frozen) * 8:
        raise ValueError('SIDE_ROLE_COVERAGE')
    fingerprint = digest(json.dumps(hashes, sort_keys=True).encode())
    out = []
    mirror = ('model_probability', 'tier', 'quoted_line', 'quoted_odds', 'quote_captured_utc', 'scored_at_utc', 'production_authorized', 'source_row_json', 'quote_id', 'action_status')
    for gid in sorted(frozen, key=lambda k: (utc(frozen[k]['KickoffCT']), k)):
        f = frozen[gid]
        q = quotes[f['EventID']]
        for market, (label, component, alias, selections) in COMPONENTS.items():
            strategy = strategies[gid, 'ML' if market == 'Moneyline' else 'Total']
            if (strategy['EventID'], strategy['Away'], strategy['Home']) != (f['EventID'], f['Away'], f['Home']):
                raise ValueError('STRATEGY_IDENTITY')
            if (q['Away'], q['Home']) != (f['Away'], f['Home']):
                raise ValueError('QUOTE_IDENTITY')
            for side in selections:
                try:
                    a, b = (sides[gid, market, side, role] for role in ('CHAMPION', 'CHALLENGER'))
                except KeyError as e:
                    raise ValueError('SIDE_ROLE_COVERAGE') from e
                if any(a[k] != b[k] for k in mirror):
                    raise ValueError('MIRRORED_ROLE_CONFLICT')
                if (a['model_version'], b['model_version']) != (component, alias):
                    raise ValueError('COMPONENT_IDENTITY')
                if a['source_sha256'] != hashes['DUAL_MODEL_SCORES.csv'] or b['source_sha256'] != hashes['DUAL_MODEL_SCORES.csv']:
                    raise ValueError('STRATEGY_HASH_REFERENCE')
                if json.loads(a['source_row_json']) != strategy:
                    raise ValueError('EMBEDDED_STRATEGY_CONFLICT')
                start, quote, score = utc(f['KickoffCT']), utc(a['quote_captured_utc']), utc(a['scored_at_utc'])
                if not (quote == utc(q['CapturedUTC']) == utc(strategy['CapturedUTC']) == utc(metadata['captured_utc']) == utc(f['QuoteCapturedUTC'])):
                    raise ValueError('QUOTE_TIME_CONFLICT')
                if utc(strategy['KickoffCT']) != start or not quote < start or not score < start:
                    raise ValueError('START_OR_SCORE_TIME_CONFLICT')
                if a['production_authorized'] != '0':
                    raise ValueError('UNEXPECTED_SOURCE_AUTHORIZATION')
                price = number(a['quoted_odds'])
                expected_price = number(q[side + 'ML'] if market == 'Moneyline' else q[side + 'Odds'])
                if price != expected_price or abs(price) < 100:
                    raise ValueError('PRICE_CONFLICT')
                line = None if market == 'Moneyline' else number(a['quoted_line'])
                if market == 'Total' and (line != number(q['Total']) or not (2 * line).is_integer()):
                    raise ValueError('TOTAL_LINE_CONFLICT')
                selected = strategy['Selection'] == (f[side] if market == 'Moneyline' else side)
                original_p = strategy['ChampionP']
                if original_p != strategy['ChallengerP'] or bool(a['model_probability']) != (bool(original_p) and selected):
                    raise ValueError('SELECTED_SIDE_SUPPORT_CONFLICT')
                if a['model_probability'] and number(a['model_probability']) != number(original_p):
                    raise ValueError('PROBABILITY_COPY_CONFLICT')
                if strategy['ChampionTier'] != strategy['ChallengerTier'] or a['tier'] != (strategy['ChampionTier'] if selected else 'Pass'):
                    raise ValueError('ORIGINAL_TIER_CONFLICT')
                tier = a['tier']
                r = dict(
                    probability_record_id='shared:' + digest(json.dumps([gid, component, side, quote, line, price]).encode()),
                    event_id=gid, bookmaker_event_id=f['EventID'], sport='NCAAFB', market='MONEYLINE' if market == 'Moneyline' else 'TOTAL',
                    selection=side.upper(), line=line, start_time_utc=start, quote_as_of_utc=quote, score_as_of_utc=score,
                    quote_id=a['quote_id'], quote_id_status='ARCHIVED_QUOTE_KEY_NATIVE_MARKET_STATUS_UNVERIFIED',
                    bookmaker='Bovada', american_price=price,
                    implied_break_even=-price / (100 - price) if price < 0 else 100 / (100 + price),
                    line_source=PREFIX + 'ALL_QUOTES_TODAY_AND_FUTURE.csv',
                    model_label=label, model_family=label, model_release_id=component, model_role='SHARED_COMPONENT',
                    model_identity_status='SOURCE_DECLARED_COMPONENT_NOT_NEW_RELEASE_CERTIFICATION',
                    source_roles=['CHAMPION', 'CHALLENGER'], source_model_identifiers=[a['model_version'], b['model_version']],
                    scorer_version='ARCHIVED_OUTPUT_COPY', adapter_version=VERSION,
                    input_bundle_id='W12-SHARED:' + fingerprint, input_hash=fingerprint, source_hashes=hashes,
                    feature_cutoff_utc=None, declared_feature_cutoff=strategy['FeatureCutoff'],
                    feature_timing_status='DECLARED_CUTOFF_NOT_INDEPENDENTLY_VERIFIED',
                    input_status='HASH_VERIFIED_FEATURE_CUTOFF_UNVERIFIED',
                    srs_batch_observed_utc_claim=srs['observed_utc'] if market == 'Moneyline' else None,
                    srs_timing_basis='LOCAL_BATCH_CLAIM_NOT_PER_PAGE_CAPTURE' if market == 'Moneyline' else None,
                    archived_probability=number(original_p) if original_p and selected else None,
                    archived_probability_basis=a['model_probability_provenance'], p_win_given_decisive=None,
                    p_win=None, p_push=None, p_loss=None, probability_status='UNSUPPORTED',
                    probability_reason='OUTSIDE_ORIGINAL_SELECTED_DOMAIN',
                    original_tier=tier, original_action_status=a['action_status'],
                    eligibility_status='PASS' if tier == 'Pass' else 'LEAN' if tier == 'Lean' else 'BLOCKED',
                    eligibility_reason='ORIGINAL_PASS_RETAINED' if tier == 'Pass' else 'ORIGINAL_LEAN_RETAINED_RESEARCH_ONLY' if tier == 'Lean' else 'RESEARCH_ONLY_NO_OPERATIONAL_AUTHORIZATION',
                    wager_authorized=False, research_state='EXPLORATORY', approval_state='UNREVIEWED',
                    comparison_cohort_id='W12-FROZEN-61-20261119', settlement_status='UNSETTLED',
                    actual_outcome=None, settled_at_utc=None, settlement_reason='PREGAME_SNAPSHOT_NO_OUTCOME_JOIN',
                )
                if r['archived_probability'] is not None:
                    p = r['archived_probability']
                    if not 0 <= p <= 1:
                        raise ValueError('INVALID_PROBABILITY')
                    if market == 'Total' and line.is_integer():
                        r['probability_reason'] = 'PUSH_PROBABILITY_UNAVAILABLE'
                    else:
                        r.update(p_win=p, p_push=0.0, p_loss=1 - p, probability_status='SUPPORTED',
                                 probability_reason='ARCHIVED_TWO_WAY_ML_ESTIMATE' if market == 'Moneyline' else 'ARCHIVED_UNVALIDATED_RESEARCH_HALF_POINT_NO_PUSH')
                        validate_vector([r[k] for k in ('p_win', 'p_push', 'p_loss')])
                out.append(r)
    if len({r['probability_record_id'] for r in out}) != len(out):
        raise ValueError('DUPLICATE_OUTPUT_ID')
    return out


def load_component_sources(root):
    frozen, _, _, hashes = load_sources(root)
    path = root / ARCHIVE
    if digest(path.read_bytes()) != ARCHIVE_SHA:
        raise ValueError('ARCHIVE_HASH_MISMATCH')
    hashes = dict(hashes, archive_sha256=ARCHIVE_SHA)
    with zipfile.ZipFile(path) as z:
        names = ['ALL_SIDES_BOTH_MODELS.csv', 'DUAL_MODEL_SCORES.csv', 'ALL_QUOTES_TODAY_AND_FUTURE.csv', 'QUOTE_METADATA.json', 'PUBLISHED_SRS_GATES.json']
        data = {n: z.read(PREFIX + n) for n in names}
    hashes.update({n: digest(b) for n, b in data.items()})
    read = lambda n: list(csv.DictReader(io.StringIO(data[n].decode())))
    return frozen, read(names[0]), read(names[1]), read(names[2]), json.loads(data[names[3]]), json.loads(data[names[4]]), hashes


def summarize(rows):
    return dict(adapter_version=VERSION, records=len(rows), games=len({r['event_id'] for r in rows}),
                components={label: dict(records=sum(r['model_label'] == label for r in rows),
                                        statuses=dict(Counter(r['probability_status'] for r in rows if r['model_label'] == label))) for label, *_ in COMPONENTS.values()},
                source_roles_per_component=['CHAMPION', 'CHALLENGER'], independent_challengers_created=0,
                eligibility=dict(Counter(r['eligibility_status'] for r in rows)),
                unknown_feature_cutoffs=sum(r['feature_cutoff_utc'] is None for r in rows),
                authorized_rows=sum(r['wager_authorized'] for r in rows), outcomes_joined=0,
                source_hashes=rows[0]['source_hashes'] if rows else {})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-dir', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    rows = project(*load_component_sources(args.source_dir))
    with args.out.open('x') as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True, allow_nan=False) + '\n')
    print(json.dumps(summarize(rows), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
