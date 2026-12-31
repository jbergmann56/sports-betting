"""Predeclared within-year provenance diagnostics; fixed archived probabilities."""
import json,sys
from pathlib import Path
from scripts.research.ncaafb_outcome_tier_sensitivity import summarize
from scripts.research.ncaafb_frozen_paired_comparison import load_cohort,groups,means,PIN

def cell(rows,replicates=5000):
    if not rows:return dict(records=0,original_keys=0,equal_key=None,descriptive_brier_delta_95=None,descriptive_logloss_delta_95=None,interval_status='UNAVAILABLE_EMPTY_CELL')
    return summarize(rows,replicates=replicates,seed=20261231)

def evaluate(rows,replicates=5000):
    if len(rows)!=1075 or len(groups(rows))!=963:raise ValueError('cohort counts')
    years={}
    for y in ['2021','2022','2024']:
        rr=[r for r in rows if r['test_year']==y]
        a=[r for r in rr if r['outcome_tier']=='stored_original_scores'];b=[r for r in rr if r['outcome_tier']!='stored_original_scores']
        keys_a=set(r['game_key'] for r in a);keys_b=set(r['game_key'] for r in b)
        if keys_a & keys_b:raise ValueError('key crosses provenance groups')
        years[y]=dict(stored_original=cell(a,replicates),other_sources=cell(b,replicates),records=len(rr),keys=len(keys_a|keys_b),shared_keys=0)
    if sum(v['records'] for v in years.values())!=1075:raise ValueError('unhandled year')
    if sum(v['keys'] for v in years.values())!=963:raise ValueError('key conservation')
    # Point reconciliation only: no prior full-cohort bootstrap is rerun.
    reconciled={}
    for kind in ['stored_original','other_sources']:
        cells=[v[kind] for v in years.values() if v[kind]['original_keys']]
        n=sum(c['original_keys'] for c in cells)
        reconciled[kind]={m:sum(c['original_keys']*c['equal_key'][m] for c in cells)/n for m in ['brier_delta_model_minus_market','logloss_delta_model_minus_market']}
    return dict(frozen_cohort_sha256=PIN,records=1075,original_keys=963,years=years,reconstructed_aggregate_group_deltas=reconciled,bootstrap=dict(replicates=replicates,seed=20261231,unit='original key within year/provenance',minimum_keys=30),full_cohort_bootstraps_rerun=0,interpretation='Descriptive subgroup comparisons, not causal provenance effects or untouched holdout certification. Empty/tiny cells retained; intervals unadjusted for multiplicity/dependence.')

if __name__=='__main__':
    out=evaluate(load_cohort(sys.argv[1]));Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n')
    for year,groups_ in out['years'].items():
        for kind in ['stored_original','other_sources']:
            c=groups_[kind]
            print(year,kind,c['records'],c['original_keys'],c['equal_key'],c['descriptive_brier_delta_95'],c['descriptive_logloss_delta_95'],c['interval_status'])
