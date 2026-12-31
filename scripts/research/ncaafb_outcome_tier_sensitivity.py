"""Predeclared provenance sensitivity on fixed archived probabilities; no fitting."""
import hashlib,json,sys
from collections import Counter
from pathlib import Path
import numpy as np
from scripts.research.ncaafb_frozen_paired_comparison import load_cohort,groups,means,PIN

TIERS={'stored_original_scores':846,'later_master':50,'fixture_overlay':55,'October_audit':9,'primary_original_line_prior_verified':1,'saved_event_pool':114}

def summarize(rows,replicates=5000,seed=20261231):
    result,values,_=means(groups(rows))
    result['year_records']=dict(Counter(r['test_year'] for r in rows))
    if len(values)<30:
        result['descriptive_brier_delta_95']=None
        result['descriptive_logloss_delta_95']=None
        result['interval_status']='UNAVAILABLE_FEWER_THAN_30_KEYS'
        return result
    delta=values[:,[0,2]]-values[:,[1,3]]
    rng=np.random.default_rng(seed);samples=[]
    for start in range(0,replicates,250):
        ix=rng.integers(len(values),size=(min(250,replicates-start),len(values)))
        samples.extend(delta[ix].mean(axis=1))
    bounds=np.quantile(samples,[.025,.975],axis=0)
    result['descriptive_brier_delta_95']=bounds[:,0].tolist()
    result['descriptive_logloss_delta_95']=bounds[:,1].tolist()
    result['interval_status']='DESCRIPTIVE_KEY_BOOTSTRAP'
    return result

def evaluate(rows,replicates=5000):
    counts=Counter(r['outcome_tier'] for r in rows)
    # Reject novel labels; counts are reported rather than inferred from source names.
    if set(counts)!=set(TIERS):raise ValueError('unexpected outcome tier labels: '+str(counts))
    if len(rows)!=1075 or len(groups(rows))!=963:raise ValueError('cohort coverage mismatch')
    tiers={t:summarize([r for r in rows if r['outcome_tier']==t],replicates) for t in sorted(counts)}
    partitions={'stored_original': [r for r in rows if r['outcome_tier']=='stored_original_scores'],
                'other_sources':[r for r in rows if r['outcome_tier']!='stored_original_scores']}
    sets={t:set(groups(rr)) for t,rr in partitions.items()}
    bykey={}
    for r in rows:bykey.setdefault(r['game_key'],set()).add(r['outcome_tier'])
    return dict(frozen_cohort_sha256=PIN,records=len(rows),original_keys=len(bykey),tier_records=dict(counts),
                tier_key_sum=sum(v['original_keys'] for v in tiers.values()),
                keys_in_multiple_tiers=sum(len(v)>1 for v in bykey.values()),
                original_other_shared_keys=len(sets['stored_original'] & sets['other_sources']),
                tiers=tiers,provenance_groups={t:summarize(rr,replicates) for t,rr in partitions.items()},
                replicates=replicates,seed=20261231,
                interpretation='Retrospective subgroup diagnostics; overlapping keys and differing season mix. No causal source effect, untouched holdout, equivalence, promotion or timing certification.')

if __name__=='__main__':
    result=evaluate(load_cohort(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['tiers','provenance_groups']},indent=2))
