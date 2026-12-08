"""Descriptive NFL refund calibration audit; no calibrator fitting or promotion.

Keeps integer, half-point and moneyline populations separate. A Jeffreys
frequency reference uses eligible earlier-season Week-8+ feature rows only.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.nfl.evaluate_projected_branches import evaluate, paired_rows

BINS = [0., .01, .025, .05, .10, 1.]


def line_population(market, line):
    if market == 'Moneyline':
        return 'moneyline'
    if market not in {'Spread', 'Total'} or not np.isfinite(line):
        raise ValueError('unsupported market or missing line')
    if abs(line-round(line)) <= 1e-9:
        return 'integer'
    if abs(2*line-round(2*line)) <= 1e-9:
        return 'half_point'
    raise ValueError('unsupported fractional line')


def wilson(successes, count):
    if not isinstance(count, (int,np.integer)) or count <= 0 or not 0 <= successes <= count:
        raise ValueError('invalid event count')
    z=1.959963984540054; rate=successes/count; den=1+z*z/count
    mid=(rate+z*z/(2*count))/den
    half=z*np.sqrt(rate*(1-rate)/count+z*z/(4*count*count))/den
    return [float(max(0,mid-half)), float(min(1,mid+half))]


def binary_scores(probabilities, outcomes):
    p=np.asarray(probabilities,float);y=np.asarray(outcomes,float)
    if p.ndim!=1 or y.shape!=p.shape or len(p)==0 or not np.isfinite(p).all() or ((p<0)|(p>1)).any() or not np.isin(y,[0,1]).all():
        raise ValueError('finite binary prediction/outcome vectors required')
    observed=np.where(y==1,p,1-p)
    return np.square(p-y), -np.log(np.maximum(observed,1e-9))


def training_reference(features, year, market):
    actual='actual_total' if market=='Total' else 'actual_margin'
    subset=features[(features.season<year)&features[actual].notna()].copy()
    if market=='Moneyline':
        push=subset.actual_margin.eq(0)
    else:
        field='market_total' if market=='Total' else 'market_margin'
        subset=subset[subset[field].notna()]
        subset=subset[np.isclose(subset[field],np.round(subset[field]),atol=1e-9,rtol=0)]
        push=subset[actual].eq(subset[field])
    if subset.empty:raise ValueError('no earlier eligible reference rows')
    events=int(push.sum());n=len(subset)
    return {'training_games':n,'training_refunds':events,'probability':(events+.5)/(n+1),
            'train_end_season':int(subset.season.max())}


def summarize(g, structural=False):
    brier,loss=binary_scores(g.p_push,g.refund)
    n=len(g);events=int(g.refund.sum())
    return {'games':n,'refunds':events,'observed_rate':events/n,
            'observed_rate_wilson95':None if structural else wilson(events,n),
            'mean_predicted_probability':float(g.p_push.mean()),
            'expected_refunds':float(g.p_push.sum()),'prediction_minus_observed':float(g.p_push.mean()-events/n),
            'brier':float(brier.mean()),'binary_logloss':float(loss.mean()),
            'zero_probability_refunds':int(((g.p_push==0)&g.refund.eq(1)).sum())}


def contrast(a,b,name):
    x=paired_rows(a,b)
    candidate=binary_scores(x.p_push_candidate,x.refund_candidate)
    control=binary_scores(x.p_push_control,x.refund_control)
    z=x[['season_candidate','week_candidate']].copy()
    z['brier_delta']=candidate[0]-control[0];z['logloss_delta']=candidate[1]-control[1]
    blocks=z.groupby(['season_candidate','week_candidate'])[['brier_delta','logloss_delta']].sum().to_numpy()
    counts=z.groupby(['season_candidate','week_candidate']).size().to_numpy()
    rng=np.random.default_rng(20261204);draws=[]
    for _ in range(2000):
        indices=rng.integers(0,len(blocks),len(blocks))
        draws.append(blocks[indices].sum(axis=0)/counts[indices].sum())
    draws=np.asarray(draws)
    return {'comparison':name,'games':len(x),'season_week_blocks':len(blocks),
            'brier_delta':float(z.brier_delta.mean()),'logloss_delta':float(z.logloss_delta.mean()),
            'brier_ci95':np.quantile(draws[:,0],[.025,.975]).tolist(),
            'logloss_ci95':np.quantile(draws[:,1],[.025,.975]).tolist(),
            'bootstrap_replicates':2000,'multiplicity_adjusted':False}


def audit(root,previous):
    root=Path(root);observations=[]
    def observe(metadata,p):
        pop=line_population(metadata['market'],metadata['line'])
        refund=int(metadata['result']==0)
        if pop=='half_point':
            assert refund==0 and abs(p[1])<1e-10
        observations.append({**metadata,'population':pop,'refund':refund,'p_push':float(p[1])})
    rerun=evaluate(root,probability_observer=observe)
    for old in previous['metrics']:
        new=next(r for r in rerun['metrics'] if all(old[k]==r[k] for k in ['family','stage','market']))
        assert all(abs(old[k]-new[k])<1e-14 for k in ['brier3','brier_decisive','logloss'])
    d=pd.DataFrame(observations)
    features=pd.read_csv(root/'results/PREGAME_FEATURES.csv')
    references=[];reference_meta=[]
    for year in sorted(d.season.unique()):
        for market in ['Spread','Moneyline','Total']:
            ref=training_reference(features,int(year),market)
            assert ref['train_end_season']<year
            reference_meta.append({'forecast_season':int(year),'market':market,**ref})
            g=d[(d.season==year)&(d.market==market)&(d.family=='market_only')&(d.stage=='original')].copy()
            g['p_push']=np.where(g.population=='half_point',0,ref['probability'])
            g['family']='prior_season_eligible_frequency';g['stage']='reference';references.append(g)
    reference=pd.concat(references,ignore_index=True)
    summary=[];bins=[];comparisons=[];season_counts=[]
    for (family,stage,market,pop),g in pd.concat([d,reference],ignore_index=True).groupby(['family','stage','market','population']):
        summary.append({'family':family,'stage':stage,'market':market,'population':pop,
                        'structural_zero_push':pop=='half_point',**summarize(g,pop=='half_point')})
        if pop=='half_point':continue
        for i,(lo,hi) in enumerate(zip(BINS[:-1],BINS[1:])):
            subset=g[(g.p_push>=lo)&(g.p_push<=hi if i==len(BINS)-2 else g.p_push<hi)]
            if len(subset):bins.append({'family':family,'stage':stage,'market':market,'population':pop,
                                       'bin_lower':lo,'bin_upper':hi,'upper_inclusive':i==len(BINS)-2,
                                       **summarize(subset)})
    canonical=d[(d.family=='market_only')&(d.stage=='original')]
    populations=[]
    for (market,pop),g in canonical.groupby(['market','population']):
        populations.append({'market':market,'population':pop,'games':len(g),'refunds':int(g.refund.sum()),
                            'observed_rate':float(g.refund.mean()),'wilson95':None if pop=='half_point' else wilson(int(g.refund.sum()),len(g))})
        for year,sub in g.groupby('season'):
            season_counts.append({'market':market,'population':pop,'season':int(year),'games':len(sub),'refunds':int(sub.refund.sum())})
        if pop=='half_point':continue
        def group(family,stage):return d[(d.family==family)&(d.stage==stage)&(d.market==market)&(d.population==pop)]
        baseline=reference[(reference.market==market)&(reference.population==pop)]
        for family in ['calibration','market','market_only']:
            comparisons.append({'market':market,'population':pop,**contrast(group(family,'projected'),group(family,'original'),family+' projected minus original')})
            comparisons.append({'market':market,'population':pop,**contrast(group(family,'projected'),baseline,family+' projected minus prior-season reference')})
        comparisons.append({'market':market,'population':pop,**contrast(group('market','projected'),group('market_only','projected'),'market projected minus projected market_only')})
    return {'experiment_id':'NFL_ELIGIBLE_PUSH_TIE_AUDIT_20261204','source_sha256':rerun['source_sha256'],
            'unique_games':974,'observed_probability_rows':len(d),'prior_metrics_reproduced':True,
            'population_counts':populations,'metrics':summary,'reliability_bins':bins,'bin_edges':BINS,
            'paired_comparisons':comparisons,'season_population_counts':season_counts,'reference_training':reference_meta,
            'reference_definition':'Jeffreys (earlier eligible Week8+ refunds + 0.5)/(games + 1); half-point probability exactly zero',
            'source_bytes_unchanged':rerun['source_bytes_unchanged'],'models_refitted':0,'prospective_games_added':0,
            'production_authority':False,'actual_cash_pnl_computed':False,
            'limitations':['Previously inspected retrospective cohort; prices may be closing and features revised.',
                           'Reliability bins and eligible-frequency reference fixed before audit; no calibrator or parameter tuning.',
                           'Wilson intervals are descriptive binomial intervals and ignore game dependence.',
                           'Paired proper-loss intervals use season-week blocks with 2000 draws and no multiplicity/refit correction.',
                           'Moneyline ties are rare; aggregate agreement does not establish calibration across games.',
                           'Historical feature/quote publication timing remains unverified.']}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source_root');p.add_argument('previous_results');p.add_argument('output')
    args=p.parse_args();r=audit(args.source_root,json.loads(Path(args.previous_results).read_text()))
    with open(args.output,'x',encoding='utf-8') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({'populations':r['population_counts'],'metrics':r['metrics']},indent=2))
