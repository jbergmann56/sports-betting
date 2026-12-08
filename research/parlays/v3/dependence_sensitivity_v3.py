#!/usr/bin/env python3
"""Research-only, exact 3-state common-shock sensitivity for frozen parlay cohort.

Independence scenario versus perfect common-rank quantile coupling, mixed by
scenario weight q. These weights are NOT estimated correlations. In both
scenarios all six game-level marginal probabilities are identical to the
frozen pregame model. No sportsbook account, API or wagering action.
"""
from __future__ import annotations
import argparse
import itertools
import json
import math
from pathlib import Path


def state_distribution(fixture: dict, mechanism: str):
    legs = fixture['legs']
    if mechanism == 'independent':
        for states in itertools.product('LPW', repeat=len(legs)):
            p = math.prod({'L': 1-float(r['p_win'])-float(r['p_push']),
                           'P': float(r['p_push']), 'W': float(r['p_win'])}[s]
                           for r,s in zip(legs, states))
            if p > 0:
                yield states, p
    elif mechanism == 'common_rank':
        # One shared Uniform(0,1); L, then P, then W for every leg.
        # Deliberately a maximally aligned scenario, NOT a dependence estimate.
        cuts = {0.0, 1.0}
        for r in legs:
            loss = 1-float(r['p_win'])-float(r['p_push'])
            cuts.add(loss)
            cuts.add(loss+float(r['p_push']))
        for a,b in zip(sorted(cuts)[:-1], sorted(cuts)[1:]):
            if b-a <= 0: continue
            u = (a+b)/2
            out = []
            for r in legs:
                loss = 1-float(r['p_win'])-float(r['p_push'])
                out.append('L' if u < loss else ('P' if u < loss+float(r['p_push']) else 'W'))
            yield tuple(out), b-a
    else:
        raise ValueError('unknown dependence scenario')


def gross_factor(states, prices):
    if 'L' in states:
        return 0.0
    survivors = [float(price) for s, price in zip(states,prices) if s=='W']
    return math.prod(survivors)


def ticket_defs(fixture):
    names = [r['id'] for r in fixture['legs']]
    tickets = {}
    for k in (1,2,3):
        for ids in itertools.combinations(range(len(names)),k):
            tickets[' + '.join(names[i] for i in ids)] = ids
    assert len(tickets) == 41
    return tickets


def scenario_metrics(fixture, mechanism):
    legs=fixture['legs']; ticket_ids=ticket_defs(fixture)
    policies={k:dict(v) for k,v in fixture['policy_fractions'].items()}
    if not set(policies['mixed']).issubset(ticket_ids) or not set(policies['singles']).issubset(ticket_ids):
        raise ValueError('Unknown original policy ticket')
    ratio=sum(policies['singles'].values())/sum(policies['mixed'].values())
    policies['mixed_matched_stake_exploratory']={k:v*ratio for k,v in policies['mixed'].items()}
    if max(sum(p.values()) for p in policies.values()) >= 1:
        raise ValueError('Fractional portfolio exposure must be below bankroll')

    sums={'p_all_35_loss':0.,'p_no_parlay_positive_payout':0.,'expected_winning_parlay_tickets':0.,
          'p_at_most_one_single_win':0.,'p_total':0.}
    results={k:{'expected_log_growth':0.,'expected_net_return_fraction':0.,
                'probability_loss_gt_20pct':0.,'expected_squared_return_fraction':0.} for k in policies}
    for states,prob in state_distribution(fixture,mechanism):
        sums['p_total']+=prob
        net={}
        grades=[]
        for name,indices in ticket_ids.items():
            outcome=[states[i] for i in indices]
            prices=[legs[i]['decimal_price'] for i in indices]
            gross=gross_factor(outcome, prices)
            net[name]=gross-1
            if len(indices)>1:
                grades.append('LOSS' if 'L' in outcome else ('PUSH' if all(s=='P' for s in outcome) else 'WIN'))
        if all(g=='LOSS' for g in grades): sums['p_all_35_loss']+=prob
        if all(g!='WIN' for g in grades): sums['p_no_parlay_positive_payout']+=prob
        sums['expected_winning_parlay_tickets']+=prob*sum(g=='WIN' for g in grades)
        if sum(s=='W' for s in states)<=1: sums['p_at_most_one_single_win']+=prob
        for k,weights in policies.items():
            wealth_growth=sum(w*net[name] for name,w in weights.items())
            if wealth_growth <= -1: raise ValueError('Nonpositive ending wealth')
            z=results[k]
            z['expected_log_growth']+=prob*math.log1p(wealth_growth)
            z['expected_net_return_fraction']+=prob*wealth_growth
            z['expected_squared_return_fraction']+=prob*wealth_growth*wealth_growth
            if wealth_growth < -0.20: z['probability_loss_gt_20pct']+=prob
    assert abs(sums['p_total']-1)<1e-10
    for z in results.values():
        variance=max(0,z.pop('expected_squared_return_fraction')-z['expected_net_return_fraction']**2)
        z['std_dev_net_return_fraction']=math.sqrt(variance)
    return {'assumption':mechanism,'ticket_outcomes':sums,'portfolios':results}


def weighted_independent_common_rank(fixture, weights=(0.,0.1,0.25,0.5,1.0)):
    independent=scenario_metrics(fixture,'independent')
    common=scenario_metrics(fixture,'common_rank')
    out=[]
    for q in weights:
        if not 0<=q<=1: raise ValueError('mixture weight outside [0,1]')
        key='expected_log_growth'
        policies={}
        for name in independent['portfolios']:
            a,b=independent['portfolios'][name],common['portfolios'][name]
            mean=(1-q)*a['expected_net_return_fraction']+q*b['expected_net_return_fraction']
            second=(1-q)*(a['std_dev_net_return_fraction']**2+a['expected_net_return_fraction']**2)+q*(b['std_dev_net_return_fraction']**2+b['expected_net_return_fraction']**2)
            policies[name]={
                'expected_log_growth':(1-q)*a[key]+q*b[key],
                'expected_net_return_fraction':mean,
                'probability_loss_gt_20pct':(1-q)*a['probability_loss_gt_20pct']+q*b['probability_loss_gt_20pct'],
                'std_dev_net_return_fraction':math.sqrt(max(0,second-mean*mean))}
        out.append({'common_rank_mixture_weight_not_correlation':q,
                    'p_all_35_parlays_loss':(1-q)*independent['ticket_outcomes']['p_all_35_loss']+q*common['ticket_outcomes']['p_all_35_loss'],
                    'p_at_most_one_single_win':(1-q)*independent['ticket_outcomes']['p_at_most_one_single_win']+q*common['ticket_outcomes']['p_at_most_one_single_win'],
                    'mixed_minus_singles_expected_log_growth':policies['mixed'][key]-policies['singles'][key],
                    'matched_stake_mixed_minus_singles_expected_log_growth':policies['mixed_matched_stake_exploratory'][key]-policies['singles'][key],
                    'portfolios':policies})
    return {'research_status':'UNFITTED_DEPENDENCE_STRESS_TEST_NOT_RECOMMENDATIONS',
            'snapshot_utc':fixture['snapshot_utc'],
            'source_ledger_sha256':fixture['source_ledger_sha256'],
            'assumption':'Each leg marginal W/P/L unchanged; common-rank ranks aligned. Weight q mixes joint scenarios; NOT a calibrated correlation coefficient.',
            'ticket_counts':{'singles':6,'pairs':15,'triples':20},'weights':out}


def main():
    p=argparse.ArgumentParser();p.add_argument('--fixture',default=str(Path(__file__).with_name('NOV10_DEPENDENCE_FIXTURE.json')))
    p.add_argument('--out',default=str(Path(__file__).with_name('DEPENDENCE_SENSITIVITY_RESULTS_20261129.json')))
    a=p.parse_args()
    result=weighted_independent_common_rank(json.loads(Path(a.fixture).read_text()))
    Path(a.out).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    for r in result['weights']:
        print(f"q={r['common_rank_mixture_weight_not_correlation']:.2f} all_loss={r['p_all_35_parlays_loss']:.4f} mixed-vs-single logΔ={r['mixed_minus_singles_expected_log_growth']:+.6f} risk20(mixed)={r['portfolios']['mixed']['probability_loss_gt_20pct']:.3f}")

if __name__=='__main__': main()
