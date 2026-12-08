"""Descriptive selected-cohort probability comparison using an existing verified ledger."""
import argparse
import itertools
import json
import math
from datetime import datetime
from pathlib import Path
from ncaafb_week12_probability_contract import digest, index
from ncaafb_week12_shared_component_contract import project, load_component_sources
from ncaafb_verification_ledger import normalize

LEDGER_SHA = '73a17b125ab5847d07eba7c8f0c993cb2d9b93164fcd2ce3ebcc871e06e19078'


def losses(p, y):
    if not math.isfinite(p) or not 0 <= p <= 1 or y not in (0, 1):
        raise ValueError('INVALID_BINARY_OBSERVATION')
    return {'binary_brier': (p-y)**2, 'log_loss': -math.log(max(p if y else 1-p, 1e-15))}


def percentile(values, q):
    v = sorted(values)
    pos = q * (len(v)-1)
    lo = int(pos)
    return v[lo] + (v[min(lo+1,len(v)-1)]-v[lo])*(pos-lo)


def exact_empirical_bootstrap(gains):
    n = len(gains)
    if not 1 <= n <= 7:
        raise ValueError('EXACT_BOOTSTRAP_SMALL_COHORT_ONLY')
    means = [sum(gains[i] for i in ids)/n for ids in itertools.product(range(n), repeat=n)]
    return {'mean':sum(gains)/n, 'empirical_percentile_95_interval':[percentile(means,.025),percentile(means,.975)],
            'enumerated_resamples':n**n, 'interpretation':'Conditional empirical resampling, not reliable small-sample or prospective validation'}


def win_rate_interval(wins, n, alpha=.05):
    """Clopper-Pearson reference interval under identical independent Bernoulli trials."""
    if not 0 <= wins <= n or n < 1:
        raise ValueError('INVALID_COUNTS')
    def bisect(fn, target, increasing):
        lo, hi = 0., 1.
        for _ in range(90):
            p = (lo+hi)/2
            if (fn(p) < target) == increasing:lo=p
            else:hi=p
        return (lo+hi)/2
    tail = lambda p:sum(math.comb(n,k)*p**k*(1-p)**(n-k) for k in range(wins,n+1))
    cdf = lambda p:sum(math.comb(n,k)*p**k*(1-p)**(n-k) for k in range(wins+1))
    return [0. if wins==0 else bisect(tail,alpha/2,True),
            1. if wins==n else bisect(cdf,alpha/2,False)]


def evaluate(records, frozen_rows, ledger_rows):
    frozen, ledger = index(frozen_rows,'GameID'), index(ledger_rows,'game_id')
    if set(frozen) != set(ledger):
        raise ValueError('LEDGER_COHORT_MISMATCH')
    lookup = {(r['event_id'],r['market'],r['selection']):r for r in records}
    if len(lookup) != len(records):raise ValueError('DUPLICATE_RECORD')
    rows, selected = [], set()
    for r in records:
        if r['probability_status'] != 'SUPPORTED':continue
        key = (r['event_id'],r['market'])
        if key in selected:raise ValueError('DUPLICATE_PHYSICAL_CONTRACT')
        selected.add(key)
        f, l = frozen[r['event_id']], ledger[r['event_id']]
        if l['status'] != 'PRIMARY_VERIFIED':raise ValueError('UNVERIFIED_OUTCOME')
        if list(map(normalize,l['matchup'].split(' @ '))) != [normalize(f['Away']),normalize(f['Home'])]:
            raise ValueError('OUTCOME_IDENTITY_CONFLICT')
        if l['game_date'] != datetime.fromisoformat(f['KickoffCT']).date().isoformat():raise ValueError('OUTCOME_DATE_CONFLICT')
        af,hf = l['away_final'],l['home_final']
        if type(af) is not int or type(hf) is not int or min(af,hf)<0:raise ValueError('INVALID_SCORE')
        if r['p_push'] != 0:raise ValueError('BINARY_COMPARISON_REQUIRES_ZERO_PUSH')
        if r['market']=='MONEYLINE':
            if r['selection'] not in ('AWAY','HOME'):raise ValueError('INVALID_SELECTION')
            if af==hf:raise ValueError('UNSUPPORTED_TIED_MONEYLINE')
            y = int((af>hf) if r['selection']=='AWAY' else (hf>af))
            opposite = 'HOME' if r['selection']=='AWAY' else 'AWAY'
        elif r['market']=='TOTAL':
            if r['selection'] not in ('OVER','UNDER'):raise ValueError('INVALID_SELECTION')
            delta=af+hf-r['line']
            if delta==0:raise ValueError('UNSUPPORTED_PUSH')
            y=int(delta>0 if r['selection']=='OVER' else delta<0)
            opposite='UNDER' if r['selection']=='OVER' else 'OVER'
        else:raise ValueError('UNSUPPORTED_MARKET')
        other=lookup[r['event_id'],r['market'],opposite]
        if other['quote_as_of_utc']!=r['quote_as_of_utc'] or other['line']!=r['line']:
            raise ValueError('PAIRED_QUOTE_CONFLICT')
        p=r['p_win'];q=r['implied_break_even']/(r['implied_break_even']+other['implied_break_even'])
        m,b=losses(p,y),losses(q,y)
        rows.append(dict(game_id=r['event_id'],probability_record_id=r['probability_record_id'],market=r['market'],
                         model_id=r['model_release_id'],selection=r['selection'],line=r['line'],
                         matchup=l['matchup'],away_final=af,home_final=hf,won=y,
                         archived_probability=p,market_no_vig_probability=q,model_losses=m,market_losses=b,
                         gains_market_minus_model={k:b[k]-m[k] for k in m},source_url=l['source_url'],
                         original_tier=r['original_tier'],eligibility_status=r['eligibility_status'],
                         quote_as_of_utc=r['quote_as_of_utc'],score_as_of_utc=r['score_as_of_utc'],
                         feature_cutoff_utc=r['feature_cutoff_utc'],wager_authorized=False))
    groups={}
    for market in sorted({r['market'] for r in rows}):
        rs=[r for r in rows if r['market']==market];n=len(rs);w=sum(r['won'] for r in rs)
        groups[market]=dict(games=n,wins=w,losses=n-w,hit_rate=w/n,
                            hit_rate_95_reference_interval=win_rate_interval(w,n),
                            mean_archived_probability=sum(r['archived_probability'] for r in rs)/n,
                            mean_market_probability=sum(r['market_no_vig_probability'] for r in rs)/n,
                            model={k:sum(r['model_losses'][k] for r in rs)/n for k in ('binary_brier','log_loss')},
                            market={k:sum(r['market_losses'][k] for r in rs)/n for k in ('binary_brier','log_loss')},
                            paired_gain={k:exact_empirical_bootstrap([r['gains_market_minus_model'][k] for r in rs]) for k in ('binary_brier','log_loss')})
    return dict(research_state='DESCRIPTIVE_SELECTED_RETROSPECTIVE_COMPARISON',
                input_probability_records=len(records),unsupported_records_excluded=sum(r['probability_status']!='SUPPORTED' for r in records),
                selected_contracts=len(rows),unique_selected_games=len({r['game_id'] for r in rows}),groups=groups,rows=rows,
                metrics='Binary Brier=(p-y)^2, not the sum over two categories; natural-log loss; boundary floor1e-15 inactive here',
                uncertainty='Empirical bootstrap conditioned on tiny observed cohorts; exact hit-rate reference assumes identical independent trials. Neither resolves season/game dependence, calibration, selection or model-family uncertainty.',
                new_verified_prospective_games=0,model_authority_changed=False,actual_cash_pnl=None)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-dir',type=Path,required=True)
    p.add_argument('--verification-ledger',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if digest(args.verification_ledger.read_bytes())!=LEDGER_SHA:raise ValueError('LEDGER_HASH_MISMATCH')
    sources=load_component_sources(args.source_dir)
    records=project(*sources)
    ledger=json.loads(args.verification_ledger.read_text())
    result=evaluate(records,sources[0],ledger['rows'])
    if {k:g['games'] for k,g in result['groups'].items()}!={'MONEYLINE':5,'TOTAL':2}:raise ValueError('FIXED_SELECTED_COHORT_MISMATCH')
    result.update(verification_ledger_sha256=LEDGER_SHA,source_hashes=sources[-1])
    with args.out.open('x') as f:f.write(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps(result['groups'],indent=2,sort_keys=True))


if __name__=='__main__':main()
