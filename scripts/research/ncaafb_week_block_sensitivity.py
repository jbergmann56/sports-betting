"""Descriptive year-stratified original-week bootstrap on the fixed cohort."""
import hashlib,json,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scripts.research.ncaafb_frozen_paired_comparison import load_cohort,groups,PIN

def build_blocks(rows):
    g=groups(rows);years=defaultdict(lambda:defaultdict(list))
    for key,values in g.items():
        year,week=key.split('|')[:2]
        a=np.mean(values,axis=0);years[year][week].append(a[[0,2]]-a[[1,3]])
    result={}
    for year,weeks in years.items():
        names=list(weeks);sizes=np.array([len(weeks[w]) for w in names]);sums=np.array([np.sum(weeks[w],axis=0) for w in names])
        result[year]=dict(labels=names,sizes=sizes,sums=sums,keys=int(sizes.sum()),share=float(sizes.sum()/len(g)))
    return result,len(g)

def sample_means(sums,sizes,ix):
    return sums[ix].sum(axis=1)/sizes[ix].sum(axis=1)[:,None]

def evaluate(rows,replicates=5000,seed=20261230):
    years,n=build_blocks(rows);rng=np.random.default_rng(seed);samples=np.zeros((replicates,2));point=np.zeros(2);meta={}
    for year in sorted(years):
        y=years[year];b=len(y['labels']);ix=rng.integers(0,b,size=(replicates,b))
        samples+=y['share']*sample_means(y['sums'],y['sizes'],ix)
        point+=y['share']*y['sums'].sum(axis=0)/y['keys']
        meta[year]=dict(original_keys=y['keys'],fixed_key_share=y['share'],original_week_blocks=b,
            keys_by_original_week=dict(zip(y['labels'],map(int,y['sizes']))))
    bounds=np.quantile(samples,[.025,.975],axis=0)
    return dict(records=len(rows),original_keys=n,year_blocks=meta,bootstrap_replicates=replicates,bootstrap_seed=seed,
        brier_delta_model_minus_market=float(point[0]),logloss_delta_model_minus_market=float(point[1]),
        descriptive_week_block_brier_delta_95=bounds[:,0].tolist(),descriptive_week_block_logloss_delta_95=bounds[:,1].tolist(),
        interpretation='Within-year original-week clusters with fixed original year-key shares. Stored week labels are not calendar/timing certification; years are not resampled.')

if __name__=='__main__':
    rows=load_cohort(sys.argv[1]);r=evaluate(rows);prior=json.loads(Path(sys.argv[2]).read_text())
    if prior['frozen_cohort_sha256']!=PIN:raise ValueError('prior cohort identity mismatch')
    for metric in ['brier','logloss']:
        k=metric+'_delta_model_minus_market'
        if abs(r[k]-prior['equal_key'][k])>1e-12:raise ValueError('point estimate drift')
    r['frozen_cohort_sha256']=PIN;r['prior_comparison_sha256']=hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest()
    r['prior_key_brier_delta_95']=prior['equal_key']['descriptive_brier_delta_95'];r['prior_key_logloss_delta_95']=prior['equal_key']['descriptive_logloss_delta_95']
    Path(sys.argv[3]).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
