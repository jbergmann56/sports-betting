"""Hash-pinned fixed61 retrospective SP+ ML scoring; never emits eligibility or stakes."""
import argparse
import csv
import io
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from gambling.odds import break_even_probability
from ncaafb_paired_margin import HASHES, checked_bytes, unique, quantile, CONFLICT_ID
from ncaafb_verification_ledger import load_verification_ledger

DEFAULT_CLIP = 1e-12


def probability(p):
    p = float(p)
    if not math.isfinite(p) or not 0 <= p <= 1:
        raise ValueError('INVALID_PROBABILITY')
    return p


def paired_market(home, away):
    try:
        prices = [float(home), float(away)]
    except (ValueError, TypeError):
        raise ValueError('UNSUPPORTED_MISSING_ML_PRICE') from None
    if any(not math.isfinite(x) or abs(x) < 100 for x in prices):
        raise ValueError('INVALID_ML_PRICE')
    h, a = [break_even_probability(x) for x in prices]
    return h / (h + a), h + a - 1


def loss(p, y, clip=DEFAULT_CLIP):
    p = probability(p)
    if type(y) is not int or y not in (0, 1):
        raise ValueError('INVALID_BINARY_OUTCOME')
    if clip is not None and (not math.isfinite(clip) or not 0 < clip < .5):
        raise ValueError('INVALID_NUMERICAL_CLIP')
    likelihood = p if y else 1 - p
    logloss = (None if likelihood == 0 else -math.log(likelihood)) if clip is None else -math.log(min(1 - clip, max(clip, likelihood)))
    return {'brier': (p - y) ** 2, 'log_loss': logloss}


def rounding_bounds(p, y):
    # Hypothetical nearest-percentage-point interval, not a source guarantee.
    lo, hi = max(0, p - .005), min(1, p + .005)
    values = [loss(q, y) for q in (lo, hi)]
    return {k: [min(v[k] for v in values), max(v[k] for v in values)] for k in ('brier', 'log_loss')}


def load_games(frozen_path, ledger_path):
    data = checked_bytes(frozen_path, HASHES['frozen'])
    ledger = checked_bytes(ledger_path, HASHES['ledger'])
    frozen = unique(csv.DictReader(io.StringIO(data.decode())), 'GameID')
    reviewed = unique(json.loads(ledger)['rows'], 'game_id')
    if len(frozen) != 61 or set(frozen) != set(reviewed):
        raise ValueError('FIXED61_COHORT_MISMATCH')
    # Reuse existing structural validator; scores are the same pinned ledger,
    # not a fresh settlement source or independent website verification.
    scores = {gid: {'AwayFinal': r['away_final'], 'HomeFinal': r['home_final']} for gid, r in reviewed.items()}
    primary, _ = load_verification_ledger(ledger_path, frozen, scores, require_complete=True)
    games = []
    for gid in sorted(frozen):
        f, r = frozen[gid], primary[gid]
        p, overround = paired_market(f['HomeML'], f['AwayML'])
        games.append({'game_id': gid, 'away': f['Away'], 'home': f['Home'],
                      'home_win': int(r['home_final'] > r['away_final']),
                      'spplus_home_p': probability(f['SPPlusHomeWinP']), 'market_home_p': p,
                      'home_american': float(f['HomeML']), 'away_american': float(f['AwayML']),
                      'overround': overround, 'original_ml_tier': f['MLTierShared'],
                      'book_source': f['BookSource'], 'quote_utc': f['QuoteCapturedUTC'],
                      'declared_spplus_observed_utc': f['SPPlusObservedUTC'],
                      'timing_status': f['SPPlusTimingStatus'], 'kickoff_conflict': gid == CONFLICT_ID})
    return games


def summarize(games, reps=20000, seed=20261212):
    if not games or reps < 100:
        raise ValueError('INVALID_COHORT_OR_BOOTSTRAP')
    games = sorted(games, key=lambda g: g['game_id'])
    unique(games, 'game_id')
    n = len(games)
    vectors = {m: [loss(g[m + '_home_p'], g['home_win']) for g in games] for m in ('spplus', 'market')}
    metrics = {m: {k: sum(v[k] for v in vs) / n for k in ('brier', 'log_loss')} for m, vs in vectors.items()}
    raw = [loss(g['spplus_home_p'], g['home_win'], None)['log_loss'] for g in games]
    clipped_6 = [loss(g['spplus_home_p'], g['home_win'], 1e-6)['log_loss'] for g in games]
    bounds = [rounding_bounds(g['spplus_home_p'], g['home_win']) for g in games]
    diffs = {k: [a[k] - b[k] for a, b in zip(vectors['spplus'], vectors['market'])] for k in ('brier', 'log_loss')}
    rng = random.Random(seed)
    draws = {k: [] for k in diffs}
    for _ in range(reps):
        ids = rng.choices(range(n), k=n)
        for k in diffs:
            draws[k].append(sum(diffs[k][i] for i in ids) / n)
    paired = {k: {'mean_spplus_minus_market': sum(v) / n, 'paired_percentile95': [quantile(draws[k], p) for p in (.025, .975)]} for k, v in diffs.items()}
    return {'n_games': n, 'home_wins': sum(g['home_win'] for g in games),
            'metrics': metrics, 'paired': paired,
            'endpoint_games': [g['game_id'] for g in games if g['spplus_home_p'] in (0, 1)],
            'endpoint_misses': sum(v is None for v in raw),
            'spplus_raw_log_loss': None if any(v is None for v in raw) else sum(raw) / n,
            'spplus_raw_log_loss_status': 'POSITIVE_INFINITY_ENDPOINT_MISS' if any(v is None for v in raw) else 'FINITE',
            'spplus_log_loss_clip_1e_6': sum(clipped_6) / n,
            'rounding_sensitivity_mean_loss_bounds': {k: [sum(b[k][i] for b in bounds) / n for i in (0, 1)] for k in ('brier', 'log_loss')},
            'rounding_sensitivity_mean_spplus_minus_market_bounds': {k: [sum(b[k][i] for b in bounds) / n - metrics['market'][k] for i in (0, 1)] for k in ('brier', 'log_loss')},
            'mean_spplus_home_p': sum(g['spplus_home_p'] for g in games) / n,
            'mean_market_home_p': sum(g['market_home_p'] for g in games) / n,
            'bootstrap': {'replicates': reps, 'seed': seed, 'unit': 'physical_game', 'method': 'paired percentile'},
            'rounding_assumption': 'p +/- .005 truncated to [0,1]; outcome-wise best/worst envelopes, not confidence intervals or recalibration'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frozen', type=Path, required=True)
    p.add_argument('--verification-ledger', type=Path, required=True)
    p.add_argument('--bootstrap-reps', type=int, default=20000)
    p.add_argument('--seed', type=int, default=20261212)
    a = p.parse_args()
    games = load_games(a.frozen, a.verification_ledger)
    out = {'research_state': 'RETROSPECTIVE_FIXED61_ROUNDED_ML_DIAGNOSTIC',
           'model_id': 'NCAAFB-SPPLUS-PUBLISHED-BASELINE-V1-20261117',
           'market_baseline_id': 'NCAAFB-PAIRED-NOVIG-ML-BASELINE-V1-20261118',
           'source_sha256': {k: HASHES[k] for k in ('frozen', 'ledger')},
           'log_loss_numeric_clip': DEFAULT_CLIP, 'brier_uses_raw_p': True,
           'new_prospective_games': 0, 'wager_authorized': False,
           'coverage': {'physical_games': len(games), 'paired_quotes': len(games), 'primary_finals': len(games),
                        'original_ml_tiers': dict(Counter(g['original_ml_tier'] for g in games)),
                        'missing_probabilities_or_prices': 0,
                        'nearest_percent_grid_matches': sum(abs(100 * g['spplus_home_p'] - round(100 * g['spplus_home_p'])) < 1e-9 for g in games),
                        'declared_observation_before_original_quote': 0,
                        'independently_certified_chronology_games': 0},
           'full61': summarize(games, a.bootstrap_reps, a.seed),
           'exclude_preidentified_kickoff_conflict60': summarize([g for g in games if not g['kickoff_conflict']], a.bootstrap_reps, a.seed),
           'games': games}
    print(json.dumps(out, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__': main()
