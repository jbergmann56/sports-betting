"""Descriptive fixed61 favorite-price reliability; no optimized cuts or probability refit."""
import argparse
import json
import math
from collections import Counter
from pathlib import Path
from statistics import NormalDist

from ncaafb_spplus_ml import load_games, summarize
from ncaafb_paired_margin import HASHES, unique

BANDS = ('a_le_minus1000', 'minus1000_lt_a_le_minus300',
         'minus300_lt_a_le_minus150', 'minus150_lt_a_le_minus100')
EXPECTED_COUNTS = (9, 22, 23, 7)
PRIOR_SCORES = {'spplus': {'brier': .1810114754098361, 'log_loss': .5452353770128351},
                'market': {'brier': .17264830772538023, 'log_loss': .5269293708022651}}


def price_band(price):
    a = float(price)
    if not math.isfinite(a) or a > -100:
        raise ValueError('OUTSIDE_FIXED_FAVORITE_PRICE_DOMAIN')
    return BANDS[0 if a <= -1000 else 1 if a <= -300 else 2 if a <= -150 else 3]


def favorite_observation(g):
    if abs(g['market_home_p'] - .5) <= 1e-12:
        raise ValueError('BALANCED_PRICE_REQUIRES_SEPARATE_COHORT')
    home = g['market_home_p'] > .5
    out = dict(g)
    out.update({'favorite_side': 'HOME' if home else 'AWAY',
                'favorite_american': g['home_american'] if home else g['away_american'],
                'home_win': g['home_win'] if home else 1 - g['home_win'],
                'spplus_home_p': g['spplus_home_p'] if home else 1 - g['spplus_home_p'],
                'market_home_p': g['market_home_p'] if home else 1 - g['market_home_p']})
    # Existing generic scorer uses home_* names; these temporary fields now
    # denote the canonical favorite. Rename all such output labels below.
    out['price_band'] = price_band(out['favorite_american'])
    return out


def wilson(wins, n):
    if type(n) is not int or type(wins) is not int or n <= 0 or not 0 <= wins <= n:
        raise ValueError('INVALID_WILSON_COUNTS')
    z = NormalDist().inv_cdf(.975)
    p = wins / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    radius = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [max(0, center - radius), min(1, center + radius)]


def evaluate(games, reps=20000, seed=20261212):
    if not games:
        raise ValueError('EMPTY_COHORT')
    unique(games, 'game_id')
    canonical = sorted((favorite_observation(g) for g in games), key=lambda g: g['game_id'])
    results = []
    for i, b in enumerate(BANDS):
        selected = [g for g in canonical if g['price_band'] == b]
        if not selected:
            results.append({'price_band': b, 'n_games': 0, 'status': 'NO_GAMES'})
            continue
        s = summarize(selected, reps, seed + i)
        wins = s.pop('home_wins')
        n = s['n_games']
        mean_p = {'spplus': s.pop('mean_spplus_home_p'), 'market': s.pop('mean_market_home_p')}
        s.update({'price_band': b, 'status': 'DESCRIPTIVE_ONLY', 'favorite_wins': wins,
                  'favorite_win_rate': wins / n,
                  'favorite_win_rate_nominal_wilson95': wilson(wins, n),
                  'mean_favorite_probability': mean_p,
                  'observed_minus_mean_forecast': {m: wins / n - p for m, p in mean_p.items()},
                  'original_ml_tier_game_counts': dict(Counter(g['original_ml_tier'] for g in selected)),
                  'kickoff_conflict_game_ids': [g['game_id'] for g in selected if g['kickoff_conflict']],
                  'game_ids': [g['game_id'] for g in selected]})
        results.append(s)
    return results, canonical


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frozen', type=Path, required=True)
    p.add_argument('--verification-ledger', type=Path, required=True)
    p.add_argument('--bootstrap-reps', type=int, default=20000)
    p.add_argument('--seed', type=int, default=20261212)
    a = p.parse_args()
    games = load_games(a.frozen, a.verification_ledger)
    bands, canonical = evaluate(games, a.bootstrap_reps, a.seed)
    if tuple(b['n_games'] for b in bands) != EXPECTED_COUNTS:
        raise ValueError('PREDECLARED_BAND_MEMBERSHIP_CONFLICT')
    reconciled = {m: {k: sum(b['n_games'] * b['metrics'][m][k] for b in bands) / 61
                      for k in ('brier', 'log_loss')} for m in ('spplus', 'market')}
    if any(abs(reconciled[m][k] - PRIOR_SCORES[m][k]) > 1e-12 for m in reconciled for k in reconciled[m]):
        raise ValueError('PRIOR_SCORE_RECONCILIATION_FAILED')
    # Publish only correctly named favorite-oriented per-game fields.
    evidence = [{'game_id': g['game_id'], 'favorite_side': g['favorite_side'],
                 'favorite_american': g['favorite_american'], 'price_band': g['price_band'],
                 'favorite_win': g['home_win'], 'spplus_favorite_p': g['spplus_home_p'],
                 'market_favorite_p': g['market_home_p'], 'original_ml_tier': g['original_ml_tier'],
                 'kickoff_conflict': g['kickoff_conflict'], 'quote_utc': g['quote_utc'],
                 'declared_spplus_observed_utc': g['declared_spplus_observed_utc']} for g in canonical]
    out = {'research_state': 'RETROSPECTIVE_FIXED_BAND_RELIABILITY_DIAGNOSTIC',
           'source_sha256': {k: HASHES[k] for k in ('frozen', 'ledger')},
           'model_id': 'NCAAFB-SPPLUS-PUBLISHED-BASELINE-V1-20261117',
           'market_baseline_id': 'NCAAFB-PAIRED-NOVIG-ML-BASELINE-V1-20261118',
           'band_specification_checkpoint': 'efc2a60aaee0987b58d140385feae68f7b6fe040',
           'n_games': 61, 'balanced_price_games': 0, 'bands': bands,
           'weighted_score_reconciliation': reconciled,
           'probability_refit': False, 'threshold_optimization': False,
           'wager_authorized': False, 'new_prospective_games': 0,
           'games': evidence}
    print(json.dumps(out, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__': main()
