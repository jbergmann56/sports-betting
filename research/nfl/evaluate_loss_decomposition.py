"""Diagnose frozen V1 projection loss changes on the same 974 archived games."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.nfl.evaluate_projected_branches import evaluate, paired_rows
from research.nfl.loss_decomposition import loss_components

COMPONENTS=['push_gate_loss','decisive_loss_contribution','floor_correction','full_loss']


def diagnose(root, previous):
    rows=[]
    def observe(metadata, probabilities):
        components=loss_components(probabilities,metadata['result'])
        assert abs(components['full_loss']-metadata['logloss'])<1e-14
        rows.append({**metadata,**components,'p_push':float(probabilities[1])})
    rerun=evaluate(root,probability_observer=observe)
    assert len(rows)==17532
    for old in previous['metrics']:
        current=next(r for r in rerun['metrics'] if all(r[k]==old[k] for k in ['family','stage','market']))
        for k in ['brier3','brier_decisive','logloss']:
            assert abs(current[k]-old[k])<1e-14
    d=pd.DataFrame(rows)
    error=float(abs(d.full_loss-d.push_gate_loss-d.decisive_loss_contribution-d.floor_correction).max())
    assert error<1e-12
    summary=[]
    for (family,stage,market),g in d.groupby(['family','stage','market']):
        summary.append({'family':family,'stage':stage,'market':market,'games':len(g),
                        'push_outcomes':int(g.result.eq(0).sum()),'decisive_outcomes':int(g.result.ne(0).sum()),
                        **{k:float(g[k].mean()) for k in COMPONENTS},
                        'joint_floor_rows':int(g.joint_floor_applied.sum()),
                        'nonzero_floor_correction_rows':int(g.floor_correction.abs().gt(1e-10).sum())})
    contrasts=[];outcome_strata=[]
    def group(family,stage,market):return d[(d.family==family)&(d.stage==stage)&(d.market==market)]
    for market in ['Spread','Moneyline','Total']:
        pairs=[(f,'projected',f,'original',f+' projected minus original') for f in ['calibration','market','market_only']]
        pairs += [(f,'projected','market_only','projected',f+' projected minus projected market_only') for f in ['calibration','market']]
        for af,ast,bf,bst,name in pairs:
            x=paired_rows(group(af,ast,market),group(bf,bst,market))
            for component in COMPONENTS:
                x[component+'_delta']=x[component+'_candidate']-x[component+'_control']
            deltas=[c+'_delta' for c in COMPONENTS]
            sums=x.groupby(['season_candidate','week_candidate'])[deltas].sum()
            counts=x.groupby(['season_candidate','week_candidate']).size().to_numpy()
            values=sums.to_numpy(); rng=np.random.default_rng(20261204);draws=[]
            for _ in range(2000):
                indices=rng.integers(0,len(values),len(values))
                draws.append(values[indices].sum(axis=0)/counts[indices].sum())
            draws=np.asarray(draws)
            means={c:float(x[c+'_delta'].mean()) for c in COMPONENTS}
            assert abs(means['full_loss']-sum(means[c] for c in COMPONENTS[:-1]))<1e-12
            contrasts.append({'market':market,'comparison':name,'games':len(x),'season_week_blocks':len(values),
                              'mean_deltas':means,'ci95':{c:np.quantile(draws[:,i],[.025,.975]).tolist() for i,c in enumerate(COMPONENTS)},
                              'bootstrap_replicates':2000,'negative_favors_candidate':True,'multiplicity_adjusted':False})
            for push in [False,True]:
                subset=x[x.result_candidate.eq(0)==push]
                outcome_strata.append({'market':market,'comparison':name,'push_outcome':push,'games':len(subset),
                                       'mean_full_loss_delta':float(subset.full_loss_delta.mean()) if len(subset) else None,
                                       'sum_full_loss_delta':float(subset.full_loss_delta.sum())})
    return {'experiment_id':'NFL_V1_LOSS_DECOMPOSITION_20261204',
            'source_sha256':rerun['source_sha256'],'projection_definition':rerun['projection_definition'],
            'unique_games':974,'branch_game_cases':2922,'observed_probability_rows':len(rows),
            'prior_three_branch_metrics_reproduced':True,'max_row_identity_error':error,
            'component_denominator':'all games; decisive component is zero on push outcomes',
            'probability_floor':1e-9,'summary':summary,'paired_component_contrasts':contrasts,
            'outcome_strata_diagnostics':outcome_strata,'source_bytes_unchanged':rerun['source_bytes_unchanged'],
            'models_refitted':0,'forecasts_changed':False,'prospective_games_added':0,'production_authority':False,
            'limitations':['Previously inspected retrospective cohort; archived possibly closing prices and revised features.',
                           'Algebraic attribution explains saved loss changes, not causal feature value or future calibration.',
                           'Clipped-score contributions include an explicit numerical floor correction.',
                           'Intervals use 65 season-week blocks with 2000 draws; no multiplicity or refit uncertainty.',
                           'Outcome strata are diagnostic only; no outcome-based selection or repair tuning.']}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source_root');p.add_argument('previous_results');p.add_argument('output')
    args=p.parse_args();r=diagnose(args.source_root,json.loads(Path(args.previous_results).read_text()))
    with open(args.output,'x',encoding='utf-8') as f:json.dump(r,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({'experiment_id':r['experiment_id'],'metrics_reproduced':r['prior_three_branch_metrics_reproduced'],
                      'row_error':r['max_row_identity_error'],'summary':r['summary'],
                      'contrasts':[{k:v for k,v in x.items() if k!='ci95'} for x in r['paired_component_contrasts']]},indent=2))
