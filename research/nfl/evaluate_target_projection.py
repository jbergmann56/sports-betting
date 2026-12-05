"""Reproduce NFL projection V1 across all archived independent-model games.

Imports the explicitly hashed original module for frozen support construction;
does not refit or call archived output writers. Outputs aggregate diagnostics.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.nfl.target_projection import project_targets


EXPECTED = {
    "nfl_calibration_v2.py": "9bd4d4535de6af1c8da96ac240d68f12838e22801618fc9862a977e5e8c6b3e2",
    "results/WALK_FORWARD_ALL_CONTRACTS.csv": "0c2d933eaf4755aba772460373e0aaf079aa24893f3b0b1c06a7f65cc5c042a9",
    "results/OUTER_FITS.json": "f3b2a2585e030ddba519c4bb405e21d7a0eb4c5cfdc8f4cf5f5c276f519ae1fc",
    "results/PREGAME_FEATURES.csv": "198974ba30d5c94851718090374bc4500d3484988d5d280518fa51c13724fcc8",
}


def evaluate(root):
    root=Path(root)
    for name, digest in EXPECTED.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest: raise ValueError('source hash mismatch '+name)
    spec=importlib.util.spec_from_file_location('archived_nfl_projection_source',root/'nfl_calibration_v2.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    raw=pd.read_csv(root/'results/WALK_FORWARD_ALL_CONTRACTS.csv')
    features=pd.read_csv(root/'results/PREGAME_FEATURES.csv')
    fits=json.loads((root/'results/OUTER_FITS.json').read_text())
    old=raw[(raw.model=='NFL_CALIBRATION_V2')&raw.side.isin(['Home','Over'])]
    control=raw[(raw.model=='NFL_MARKET_ONLY_V1')&raw.side.isin(['Home','Over'])]
    assert not old.duplicated(['game_id','market']).any()
    entries=[];changes=[];flag_count=0
    max_mass_error=0.;max_push_error=0.
    for fit in fits:
        if fit['fit']['family']!='calibration':continue
        year=fit['outer_season']
        train=features[(features.season<year)&features.actual_margin.notna()]
        assert len(train)==fit['training_games']
        ids=old.loc[old.season==year,'game_id'].unique()
        test=features[features.game_id.isin(ids)]
        assert len(test)==len(ids)
        tm=fit['tie_estimate'];tie=(tm['ties']+.5)/(tm['games']+1)
        dist=m.JointDistribution(train,fit['fit'],fit['bandwidth'],tie)
        margin,total=m.point_predict(test,fit['fit'])
        q=m.probability_predict(test,fit['probability_fit'])
        for i,r in enumerate(test.itertuples()):
            ym,yt,prior,_=dist.weights(margin[i],total[i])
            requested=[q[k][i] for k in ['Spread','Moneyline','Total']]
            output=project_targets(ym,yt,prior,home_spread=-r.market_margin,total_line=r.market_total,targets=requested)
            w=output['weights'];max_mass_error=max(max_mass_error,abs(w.sum()-1))
            original=old[old.game_id==r.game_id].set_index('market')
            market=control[control.game_id==r.game_id].set_index('market')
            flagged=bool(original.loc['Spread','joint_calibration_residual']>1e-6)
            flag_count+=flagged
            changes.append({'flagged':flagged,'deltas':output['target_changes'].tolist()})
            for k,(name,side,line) in enumerate([('Spread','Home',-r.market_margin),('Moneyline','Home',None),('Total','Over',r.market_total)]):
                v=m.settlement_values(ym,yt,name,side,line)
                p=np.array([w[v>0].sum(),w[v==0].sum(),w[v<0].sum()])
                max_push_error=max(max_push_error,abs(p[1]-output['fixed_push_probabilities'][k]))
                a=original.loc[name];b=market.loc[name]
                assert a.side==b.side and a.odds==b.odds and (pd.isna(a.line) and pd.isna(b.line) or a.line==b.line)
                assert a.result==b.result
                y=int(a.result);index=0 if y>0 else 1 if y==0 else 2
                target=np.eye(3)[index]
                row={'game_id':r.game_id,'season':r.season,'week':r.week,'market':name,'result':y}
                for label,probs in [('projected',p),('original',a[['p_win','p_push','p_loss']].to_numpy(float)),('market_control',b[['p_win','p_push','p_loss']].to_numpy(float))]:
                    row[label+'_brier3']=float(np.square(probs-target).sum())
                    row[label+'_logloss']=float(-np.log(max(probs[index],1e-9)))
                    row[label+'_brier_decisive']=float((probs[0]/(probs[0]+probs[2])-(y>0))**2) if y else None
                entries.append(row)
        print('evaluated season',year, 'games',len(test),flush=True)
    d=pd.DataFrame(entries)
    assert d.game_id.nunique()==974 and len(d)==2922 and flag_count==196
    metrics=[];comparisons=[]
    for market,g in d.groupby('market'):
        for label in ['projected','original','market_control']:
            metrics.append({'market':market,'model':label,'games':len(g),
                            **{measure:float(g[label+'_'+measure].mean()) for measure in ['brier3','logloss','brier_decisive']}})
        for label in ['original','market_control']:
            delta=g.projected_logloss-g[label+'_logloss']
            x=g.assign(delta=delta).groupby(['season','week']).delta.agg(['sum','count']).to_numpy()
            rng=np.random.default_rng(20261204);draws=[]
            for _ in range(2000):
                sampled=x[rng.integers(0,len(x),len(x))]
                draws.append(float(sampled[:,0].sum()/sampled[:,1].sum()))
            comparisons.append({'market':market,'comparison':'projected minus '+label,
                                'games':len(g),'season_week_blocks':len(x),'mean_logloss_delta':float(delta.mean()),
                                'ci95':np.quantile(draws,[.025,.975]).tolist(),
                                'bootstrap_replicates':2000,'negative_favors':'projected',
                                'multiplicity_adjusted':False})
    movement=[]
    for flag in [False,True]:
        values=np.array([c['deltas'] for c in changes if c['flagged']==flag])
        for k,name in enumerate(['Spread','Moneyline','Total']):
            v=abs(values[:,k]);movement.append({'previously_flagged':flag,'market':name,'games':len(values),
                                               'mean_absolute_target_change':float(v.mean()),'maximum_absolute_target_change':float(v.max()),
                                               'games_change_over_1e6':int((v>1e-6).sum())})
    for name,digest in EXPECTED.items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
    return {'candidate_id':'NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204',
            'source_sha256':EXPECTED,'games':974,'contract_comparisons':len(d),'flagged_games':flag_count,
            'seasons':sorted(int(x) for x in d.season.unique()),'solver_success_games':len(changes),
            'max_normalization_error':float(max_mass_error),'max_push_mass_error':float(max_push_error),
            'target_movement':movement,'metrics':metrics,'paired_logloss_comparisons':comparisons,
            'source_bytes_unchanged':True,'models_refitted':0,'prospective_games_added':0,
            'original_forecasts_changed':False,'production_authority':False,
            'limitations':['Previously inspected retrospective seasons and archived possibly closing prices.',
                           'Fixed push constraints deliberately restrict the repair; other projection objectives may behave differently.',
                           'Saved hyperparameters/support reused; no nested selection for this new candidate.',
                           'Intervals are exploratory season-week block bootstrap; no multiplicity correction or refit uncertainty.',
                           'No stakes, actual cash P&L, allocation or promotion is computed.']}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source_root');p.add_argument('output')
    args=p.parse_args();result=evaluate(args.source_root)
    with open(args.output,'x',encoding='utf-8') as f:json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(result,indent=2))
