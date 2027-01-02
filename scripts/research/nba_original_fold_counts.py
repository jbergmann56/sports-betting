"""Compare only original fold season/n declarations with verified source aggregates."""
import hashlib
import json
import re
from pathlib import Path
CONFIG='df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771'
AGG='10fa06651b54d70d28413e4ee6a7d71c0363f8238a0f73a823324c868fd2014c'

class SeasonEncodingError(ValueError):pass

def reconcile(folds,source):
    if len(folds)!=5:raise ValueError('fold count')
    seen=set();table=[]
    for f in folds:
        season,n=f['season'],f['n']
        if not isinstance(season,str) or not re.fullmatch(r'\d{4}/\d{4}',season) or season in seen:raise SeasonEncodingError('season identity')
        if isinstance(n,bool) or not isinstance(n,int) or not 0<n<=20000:raise ValueError('sample count')
        seen.add(season)
        matches=[s for s in source['seasons'] if s['Season']==season]
        if len(matches)!=1:raise ValueError('source season missing/ambiguous')
        s=matches[0]
        table.append(dict(season=season,declared_n=n,source_n=s['records'],difference=n-s['records'],
            source_minimum=s['minimum'],source_maximum=s['maximum']))
    return dict(fold_season_counts=table,fold_count=len(table),declared_n_sum=sum(r['declared_n'] for r in table),
        source_n_sum=sum(r['source_n'] for r in table),all_count_differences_zero=all(r['difference']==0 for r in table),
        seasons_not_in_fold_declarations=[dict(s) for s in source['seasons'] if s['Season'] not in seen])

def audit(config,aggregate):
    c=Path(config).read_bytes();a=Path(aggregate).read_bytes()
    if hashlib.sha256(c).hexdigest()!=CONFIG or hashlib.sha256(a).hexdigest()!=AGG:raise ValueError('source pin')
    folds=json.loads(c)['fold_metrics'];selected=[{'season':f['season'],'n':f['n']} for f in folds]
    try:r=reconcile(selected,json.loads(a))
    except SeasonEncodingError:
        # Record only pre-authorized raw fields; do not map or coerce seasons.
        r=dict(status='blocked_season_encoding',raw_fold_declarations=selected,
            raw_season_types=sorted({type(f['season']).__name__ for f in selected}),
            source_count_comparison_performed=False,exact_season_mapping_verified=False)
    r.update(config_sha256=CONFIG,source_aggregate_sha256=AGG,fields_interpreted=['season','n'],
        matches_authority_declared_6276=(r['declared_n_sum']==6276) if 'declared_n_sum' in r else None,performance_values_interpreted=0,
        fold_execution_verified=False,training_membership_verified=False,new_evaluation_games=0,new_fits=0,
        new_certified_oos_games=0,evidence_class='original fold declaration/source count consistency only')
    return r

def validate(config,aggregate):
    a=audit(config,aggregate);assert a==audit(config,aggregate)
    folds=[dict(season=f'{2019+i}/{2020+i}',n=10,ml_brier='PRIVATE') for i in range(5)]
    source={'seasons':[dict(Season=f['season'],records=10,minimum='2020-01-01',maximum='2020-02-01') for f in folds]}
    r=reconcile(folds,source);assert r['all_count_differences_zero'] and 'PRIVATE' not in json.dumps(r)
    wrong=[dict(f) for f in folds];wrong[0]['n']=11
    assert not reconcile(wrong,source)['all_count_differences_zero']
    badcases=[folds[:-1], [folds[0],folds[0],*folds[2:]], [dict(folds[0],n=True),*folds[1:]]]
    for b in badcases:
        try:reconcile(b,source)
        except ValueError:pass
        else:raise AssertionError('bad declaration accepted')
    try:reconcile(folds,{'seasons':source['seasons'][1:]})
    except ValueError:pass
    else:raise AssertionError('missing source season accepted')
    assert hashlib.sha256(Path(config).read_bytes()).hexdigest()==CONFIG and hashlib.sha256(Path(aggregate).read_bytes()).hexdigest()==AGG
    a['tests']=dict(deterministic=True,sources_unchanged=True,performance_excluded=True,
        matching_counts=True,mismatch_detected=True,invalid_or_missing_fixtures=4)
    return a

if __name__=='__main__':
    import sys
    print(json.dumps(validate(sys.argv[1],sys.argv[2]),sort_keys=True,indent=2))
