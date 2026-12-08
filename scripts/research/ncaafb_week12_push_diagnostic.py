"""Post-hoc count diagnostic; reads pinned research evidence, never fits a model."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

CSV_SHA = '6762cbc7a560e7f6da10209c04c7aabd5e8b414dd275504e525f41abcbb80ec0'
RESULTS_SHA = 'fbdca2bb7172baa21cd199dda505d6dc4897faadbffac0c8bcd630d6d1d2305e'


def distribution(probabilities):
    """Exact Bernoulli convolution under conditional independence."""
    pmf = [1.0]
    for p in probabilities:
        if not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError('invalid push probability')
        nxt = [0.0] * (len(pmf) + 1)
        for k, mass in enumerate(pmf):
            nxt[k] += mass * (1-p)
            nxt[k+1] += mass * p
        pmf = nxt
    return pmf


def count_summary(ps, observed):
    if not 1 <= observed <= len(ps):
        raise ValueError('count outside diagnostic domain')
    pmf = distribution(ps)
    def quantile(q):
        cumulative = 0.0
        for k, mass in enumerate(pmf):
            cumulative += mass
            if cumulative >= q:
                return k
        return len(ps)
    tail = sum(pmf[observed:])
    return dict(expected_count=sum(ps), variance_independent=sum(p*(1-p) for p in ps),
                count_pmf_independent=pmf, central_95_predictive_count_range=[quantile(.025), quantile(.975)],
                probability_exact_observed=pmf[observed], probability_at_least_observed=tail,
                illustrative_14_comparison_union_bound=min(1.0,14*tail),
                comonotonic_shared_uniform_tail=sorted(ps, reverse=True)[observed-1],
                arbitrary_dependence_markov_tail_upper_bound=min(1.0,sum(ps)/observed))


def analyze(csv_path, results_path):
    raw = Path(csv_path).read_bytes()
    reference = Path(results_path).read_bytes()
    for data, expected in [(raw, CSV_SHA),(reference, RESULTS_SHA)]:
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError('pinned research evidence checksum mismatch')
    prior = json.loads(reference)
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    if len(rows) != 61 or len({r['game_id'] for r in rows}) != 61:
        raise ValueError('physical-game coverage conflict')
    ints = [r for r in rows if r['line_type']=='INTEGER']
    halves = [r for r in rows if r['line_type']=='HALF_POINT']
    observed = sum(r['outcome']=='PUSH' for r in ints)
    if (len(ints),len(halves),observed) != (35,26,4):
        raise ValueError('frozen partition conflict')
    output = dict(research_state='EXPLORATORY_POST_HOC_SINGLE_WEEK', wager_authorized=False,
                  model_id=prior['model_id'], feature_cutoff_utc=None,
                  declared_feature_cutoff='completed Week11 / Nov15; exact timestamp unverified',
                  quote_as_of_utc=rows[0]['quote_as_of_utc'], score_as_of_utc=rows[0]['score_as_of_utc'],
                  games=61, integer_games=35, half_point_games=26, observed_integer_pushes=observed,
                  observed_integer_push_rate=observed/35, source_csv_sha256=CSV_SHA,
                  source_results_sha256=RESULTS_SHA, upstream_source_hashes=prior['source_hashes'],
                  models={}, pushed_games=[], actual_cash_pnl=None, modeldata_import_receipt=None)
    for model in ['shadow','market']:
        ps = [float(r[model+'_push']) for r in ints]
        if any(float(r[model+'_push']) != 0 or r['outcome']=='PUSH' for r in halves):
            raise ValueError('half-point push conflict')
        result = count_summary(ps,observed)
        result['binary_push_brier'] = sum((p-int(r['outcome']=='PUSH'))**2 for p,r in zip(ps,ints))/35
        result['stress_only_probability_multipliers'] = {
            str(factor): count_summary([min(1.0,factor*p) for p in ps],observed)
            for factor in [1.5,2.0,3.0]}
        output['models'][model] = result
    output['pushed_games'] = [{k:r[k] for k in ['game_id','away_line','spread_bin','shadow_push','market_push']}
                              for r in ints if r['outcome']=='PUSH']
    return output


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--games',required=True)
    parser.add_argument('--reference',required=True)
    parser.add_argument('--out',required=True)
    args=parser.parse_args()
    result=analyze(args.games,args.reference)
    Path(args.out).write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
