"""Fixed61 descriptive margin evaluation; no fitting, probability or eligibility output."""
import argparse
import csv
import hashlib
import io
import json
import math
import random
from pathlib import Path

from ncaafb_verification_ledger import load_verification_ledger

HASHES = {
    'frozen': 'fca61cfa25ede6ca6374ddc1bf7f1de17d09f1d6adba3c3312855a516bb7a70a',
    'shadow': 'd6313cff7d1fa3663ebaa07e32864f9165b7fbe09c2a9c5bb33bf11d17dd607c',
    'ledger': '73a17b125ab5847d07eba7c8f0c993cb2d9b93164fcd2ce3ebcc871e06e19078',
}
MODELS = ('spplus', 'market', 'shadow')
PAIRS = (('spplus', 'market'), ('shadow', 'market'), ('shadow', 'spplus'))
CONFLICT_ID = '401856752'  # Original workbook/fixed kickoff difference, -225 minutes.


def checked_bytes(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('SOURCE_HASH_MISMATCH: ' + str(path))
    return data


def unique(rows, key):
    out = {}
    for row in rows:
        if not row.get(key) or row[key] in out:
            raise ValueError('DUPLICATE_OR_MISSING_ID')
        out[row[key]] = row
    return out


def number(value):
    x = float(value)
    if not math.isfinite(x):
        raise ValueError('NONFINITE_MARGIN')
    return x


def load_games(frozen_path, shadow_path, ledger_path):
    blobs = {k: checked_bytes(p, HASHES[k]) for k, p in
             [('frozen', frozen_path), ('shadow', shadow_path), ('ledger', ledger_path)]}
    frozen = unique(csv.DictReader(io.StringIO(blobs['frozen'].decode())), 'GameID')
    shadow = unique(csv.DictReader(io.StringIO(blobs['shadow'].decode())), 'game_id')
    reviewed = unique(json.loads(blobs['ledger'])['rows'], 'game_id')
    if not len(frozen) == len(shadow) == len(reviewed) == 61 or set(frozen) != set(shadow) or set(frozen) != set(reviewed):
        raise ValueError('FIXED61_COHORT_MISMATCH')
    # Scores are taken from the hash-pinned, previously reviewed ledger. This is
    # schema/identity validation, not independent re-verification of its scores.
    scores = {gid: {'AwayFinal': r['away_final'], 'HomeFinal': r['home_final']}
              for gid, r in reviewed.items()}
    primary, _ = load_verification_ledger(ledger_path, frozen, scores, require_complete=True)
    games = []
    for gid in sorted(frozen):
        f, s, r = frozen[gid], shadow[gid], primary[gid]
        margin = number(f['SPPlusHomeMargin'])
        if abs(margin - number(s['spplus_projected_home_margin'])) > 1e-12:
            raise ValueError('SPPLUS_MARGIN_CONFLICT')
        games.append({
            'game_id': gid, 'away': f['Away'], 'home': f['Home'],
            'actual_away_margin': r['away_final'] - r['home_final'],
            'predictions_away_margin': {
                'spplus': -margin,
                'market': number(s['market_expected_away_margin']),
                'shadow': number(s['shadow_expected_away_margin']),
            },
            'kickoff_conflict': gid == CONFLICT_ID,
            'quote_utc': f['QuoteCapturedUTC'],
            'declared_spplus_observed_utc': f['SPPlusObservedUTC'],
            'shadow_freeze_utc': s['freeze_created_utc'],
        })
    return games


def quantile(xs, p):
    xs = sorted(xs)
    h = (len(xs) - 1) * p
    i = int(h)
    return xs[i] + (h - i) * (xs[min(i + 1, len(xs) - 1)] - xs[i])


def summarize(games, reps=20000, seed=20261212):
    if reps < 100 or not games:
        raise ValueError('INVALID_BOOTSTRAP_OR_EMPTY_COHORT')
    games = sorted(games, key=lambda r: r['game_id'])
    unique(games, 'game_id')
    n = len(games)
    errors = {m: [number(g['predictions_away_margin'][m]) - number(g['actual_away_margin']) for g in games] for m in MODELS}
    absolute = {m: [abs(e) for e in es] for m, es in errors.items()}
    squared = {m: [e * e for e in es] for m, es in errors.items()}
    metrics = {m: {'n': n, 'mean_error_points': sum(errors[m]) / n,
                   'mae_points': sum(absolute[m]) / n,
                   'rmse_points': math.sqrt(sum(squared[m]) / n)} for m in MODELS}
    draws = {(a, b): {'mae': [], 'rmse': []} for a, b in PAIRS}
    rng = random.Random(seed)
    for _ in range(reps):
        idx = rng.choices(range(n), k=n)
        means = {m: sum(absolute[m][i] for i in idx) / n for m in MODELS}
        roots = {m: math.sqrt(sum(squared[m][i] for i in idx) / n) for m in MODELS}
        for a, b in PAIRS:
            draws[a, b]['mae'].append(means[a] - means[b])
            draws[a, b]['rmse'].append(roots[a] - roots[b])
    paired = {}
    for a, b in PAIRS:
        paired[a + '_minus_' + b] = {
            'mae_difference_points': metrics[a]['mae_points'] - metrics[b]['mae_points'],
            'rmse_difference_points': metrics[a]['rmse_points'] - metrics[b]['rmse_points'],
            'mae_percentile95_points': [quantile(draws[a, b]['mae'], p) for p in (.025, .975)],
            'rmse_percentile95_points': [quantile(draws[a, b]['rmse'], p) for p in (.025, .975)],
            'a_lower_absolute_error_games': sum(x < y for x, y in zip(absolute[a], absolute[b])),
            'b_lower_absolute_error_games': sum(x > y for x, y in zip(absolute[a], absolute[b])),
            'tied_absolute_error_games': sum(x == y for x, y in zip(absolute[a], absolute[b])),
        }
    return {'n': n, 'metrics': metrics, 'paired': paired,
            'bootstrap': {'replicates': reps, 'seed': seed, 'unit': 'physical_game',
                          'method': 'paired percentile, same resampled games for every model',
                          'limitations': 'one-week, independent-game assumption; no parameter, chronology or multiple-comparison adjustment'}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frozen', type=Path, required=True)
    p.add_argument('--shadow', type=Path, required=True)
    p.add_argument('--verification-ledger', type=Path, required=True)
    p.add_argument('--bootstrap-reps', type=int, default=20000)
    p.add_argument('--seed', type=int, default=20261212)
    a = p.parse_args()
    games = load_games(a.frozen, a.shadow, a.verification_ledger)
    out = {'research_state': 'RETROSPECTIVE_FIXED61_MARGIN_DIAGNOSTIC',
           'model_ids': {'spplus': 'NCAAFB-SPPLUS-PUBLISHED-BASELINE-V1-20261117',
                         'market': 'frozen market_expected_away_margin (key-aware quote-implied location)',
                         'shadow': 'NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119'},
           'source_sha256': HASHES, 'margin_convention': 'away minus home points; prediction minus actual error',
           'new_prospective_games': 0, 'wager_authorized': False,
           'spplus_spread_probability_status': 'UNSUPPORTED_NO_VALIDATED_CONVERSION',
           'full61': summarize(games, a.bootstrap_reps, a.seed),
           'exclude_preidentified_kickoff_conflict60': summarize([g for g in games if not g['kickoff_conflict']], a.bootstrap_reps, a.seed),
           'games': games}
    print(json.dumps(out, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
