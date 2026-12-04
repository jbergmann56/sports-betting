"""Apply the fixed V1 projection to three archived NFL branches on identical games.

No refit, projection tuning, score replacement or accounts access. The source
module and data must match the hashes pinned by the original V1 experiment.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.nfl.evaluate_target_projection import EXPECTED
from research.nfl.target_projection import project_targets

KEY = ['game_id', 'market', 'side', 'line', 'odds']
FAMILIES = {'calibration': 'NFL_CALIBRATION_V2', 'market': 'NFL_MARKET_ADJUSTED_V1',
            'market_only': 'NFL_MARKET_ONLY_V1'}


def paired_rows(candidate, control):
    if candidate.duplicated(KEY).any() or control.duplicated(KEY).any():
        raise ValueError('duplicate comparison contract')
    x = candidate.merge(control, on=KEY, how='outer', indicator=True,
                        suffixes=('_candidate', '_control'), validate='one_to_one')
    if not x['_merge'].eq('both').all():
        raise ValueError('comparison population or quote mismatch')
    for name in ['result', 'season', 'week']:
        if not x[name+'_candidate'].eq(x[name+'_control']).all():
            raise ValueError('comparison outcome or chronology mismatch')
    return x


def compare(candidate, control, name, reps=2000):
    x = paired_rows(candidate, control)
    x['delta'] = x.logloss_candidate-x.logloss_control
    blocks = x.groupby(['season_candidate', 'week_candidate']).delta.agg(['sum', 'count']).to_numpy()
    rng = np.random.default_rng(20261204)
    draws = []
    for _ in range(reps):
        sampled = blocks[rng.integers(0, len(blocks), len(blocks))]
        draws.append(sampled[:, 0].sum()/sampled[:, 1].sum())
    return {'comparison': name, 'games': len(x), 'season_week_blocks': len(blocks),
            'mean_logloss_delta': float(x.delta.mean()),
            'ci95': np.quantile(draws, [.025, .975]).tolist(), 'bootstrap_replicates': reps,
            'negative_favors_candidate': True, 'multiplicity_adjusted': False}


def evaluate(root, probability_observer=None):
    root = Path(root)
    for name, digest in EXPECTED.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError('source hash mismatch: '+name)
    spec = importlib.util.spec_from_file_location('frozen_nfl_branches', root/'nfl_calibration_v2.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    raw = pd.read_csv(root/'results/WALK_FORWARD_ALL_CONTRACTS.csv')
    features = pd.read_csv(root/'results/PREGAME_FEATURES.csv')
    fits = json.loads((root/'results/OUTER_FITS.json').read_text())
    selected = raw[raw.model.isin(FAMILIES.values()) & raw.side.isin(['Home','Over'])]
    if selected.duplicated(['model']+KEY).any(): raise ValueError('duplicate source contract')
    ids = {family: set(selected.loc[selected.model==model, 'game_id']) for family,model in FAMILIES.items()}
    assert all(len(v)==974 and v==ids['calibration'] for v in ids.values())
    rows = []; movement = []; solver_counts = {k: 0 for k in FAMILIES}
    max_mass = 0.; max_push = 0.; max_complement = 0.
    for fit in fits:
        family = fit['fit']['family']
        if family not in FAMILIES: continue
        model = FAMILIES[family]; year = fit['outer_season']
        train = features[(features.season<year) & features.actual_margin.notna()]
        test = features[(features.season==year) & features.game_id.isin(ids[family])]
        assert len(train)==fit['training_games']
        tm=fit['tie_estimate']; rate=(tm['ties']+.5)/(tm['games']+1)
        dist=m.JointDistribution(train,fit['fit'],fit['bandwidth'],rate)
        margins,totals=m.point_predict(test,fit['fit'])
        targets=m.probability_predict(test,fit['probability_fit'])
        for i,r in enumerate(test.itertuples()):
            ym,yt,prior,_=dist.weights(margins[i],totals[i])
            projected=project_targets(ym,yt,prior,home_spread=-r.market_margin,total_line=r.market_total,
                                      targets=[targets[k][i] for k in ['Spread','Moneyline','Total']])
            w=projected['weights'];solver_counts[family]+=1
            max_mass=max(max_mass,float(abs(w.sum()-1)))
            source=selected[(selected.model==model)&(selected.game_id==r.game_id)].set_index('market')
            assert len(source)==3
            flagged=bool(source.loc['Spread','joint_calibration_residual']>1e-6)
            movement.append({'family':family,'flagged':flagged,'deltas':projected['target_changes'].tolist()})
            for k,(market,side,line) in enumerate([('Spread','Home',-r.market_margin),('Moneyline','Home',None),('Total','Over',r.market_total)]):
                values=m.settlement_values(ym,yt,market,side,line)
                p=np.array([w[values>0].sum(),w[values==0].sum(),w[values<0].sum()])
                max_push=max(max_push,float(abs(p[1]-projected['fixed_push_probabilities'][k])))
                # Opposite sides are the same physical settlement, not independent games.
                opposite=np.array([w[-values>0].sum(),w[-values==0].sum(),w[-values<0].sum()])
                max_complement=max(max_complement,float(np.max(abs(opposite-p[::-1]))))
                original=source.loc[market]; y=int(original.result)
                target=np.array([y>0,y==0,y<0],float); outcome=0 if y>0 else 1 if y==0 else 2
                for stage,probs in [('original',original[['p_win','p_push','p_loss']].to_numpy(float)),('projected',p)]:
                    rows.append({'family':family,'stage':stage,'game_id':r.game_id,'market':market,
                                 'side':side,'line':original.line,'odds':original.odds,'result':y,
                                 'season':r.season,'week':r.week,
                                 'brier3':float(np.square(probs-target).sum()),
                                 'brier_decisive':float((probs[0]/(probs[0]+probs[2])-(y>0))**2) if y else None,
                                 'logloss':float(-np.log(max(probs[outcome],1e-9)))})
                    if probability_observer is not None:
                        probability_observer(dict(rows[-1]), probs.copy())
        print('evaluated',family,year,len(test),flush=True)
    d=pd.DataFrame(rows)
    assert all(v==974 for v in solver_counts.values()) and len(d)==17532
    # Explicitly audit comparator identity for every branch/stage before reporting metrics.
    for (family,stage),group in d.groupby(['family','stage']):
        paired_rows(group,d[(d.family=='market_only')&(d.stage=='projected')])
    metrics=[];seasons=[];comparisons=[]
    for keys,g in d.groupby(['family','stage','market']):
        family,stage,market=keys
        metrics.append({'family':family,'stage':stage,'market':market,'games':len(g),
                        **{name:float(g[name].mean()) for name in ['brier3','brier_decisive','logloss']}})
    for keys,g in d.groupby(['family','stage','market','season']):
        family,stage,market,season=keys
        seasons.append({'family':family,'stage':stage,'market':market,'season':int(season),
                        'games':len(g),'logloss':float(g.logloss.mean())})
    def group(family,stage,market):return d[(d.family==family)&(d.stage==stage)&(d.market==market)]
    for market in ['Spread','Moneyline','Total']:
        for family in FAMILIES:
            comparisons.append({'market':market,**compare(group(family,'projected',market),group(family,'original',market),family+' projected minus original')})
        for family in ['calibration','market']:
            comparisons.append({'market':market,**compare(group(family,'projected',market),group('market_only','projected',market),family+' projected minus projected market_only')})
    movement_summary=[]
    for family in FAMILIES:
        for flag in [False,True]:
            values=np.array([r['deltas'] for r in movement if r['family']==family and r['flagged']==flag])
            for k,market in enumerate(['Spread','Moneyline','Total']):
                v=abs(values[:,k]); movement_summary.append({'family':family,'previously_flagged':flag,'market':market,
                    'games':len(values),'mean_abs_target_change':float(v.mean()),'max_abs_target_change':float(v.max()),
                    'games_change_over_1e6':int((v>1e-6).sum())})
    for name,digest in EXPECTED.items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
    return {'experiment_id':'NFL_FIXED_PUSH_V1_THREE_BRANCH_COMPARISON_20261204',
            'projection_definition':'NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204 unchanged',
            'source_sha256':EXPECTED,'unique_games':974,'projected_branch_game_cases':sum(solver_counts.values()),
            'projected_branch_game_market_cases':len(d)//2,'solver_success_games_by_family':solver_counts,
            'max_normalization_error':max_mass,'max_push_mass_error':max_push,'max_complement_error':max_complement,
            'metrics':metrics,'season_metrics':seasons,'paired_logloss_comparisons':comparisons,
            'target_movement':movement_summary,'source_bytes_unchanged':True,'models_refitted':0,
            'prospective_games_added':0,'production_authority':False,'actual_cash_pnl_computed':False,
            'limitations':['Previously inspected retrospective seasons; archived prices may be closing.',
                           'Original fold fits and branch-specific support/hyperparameters reused; no refit or new nested selection.',
                           'Fixed prior pushes are a restrictive repair specification; numerical validity is not predictive calibration.',
                           'Intervals resample 65 season-week blocks, exploratory and not multiplicity-adjusted; no refit uncertainty.',
                           'No hypothetical profitability, Kelly allocation or actual cash P&L computed.']}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('source_root');parser.add_argument('output')
    args=parser.parse_args();result=evaluate(args.source_root)
    with open(args.output,'x',encoding='utf-8') as f:json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['source_sha256','season_metrics','target_movement']},indent=2))
