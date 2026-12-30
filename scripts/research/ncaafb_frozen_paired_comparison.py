"""Evaluate a previously frozen research cohort without fitting or changing p."""
import csv,hashlib,json,math,sys
from collections import defaultdict
from pathlib import Path
import numpy as np

PIN='a93b703e77149c9575bf87c147d43102f8a100adcdf033f456639f50e03664e8'
NAMES=['model_brier','market_brier','model_logloss','market_logloss']
def load_cohort(path,expected=PIN):
    b=Path(path).read_bytes()
    if hashlib.sha256(b).hexdigest()!=expected:raise ValueError('frozen cohort hash mismatch')
    return list(csv.DictReader(b.decode().splitlines()))

def groups(rows):
    out=defaultdict(list);seen=set()
    for r in rows:
        if r['forecast_index0'] in seen:raise ValueError('duplicate forecast index')
        seen.add(r['forecast_index0'])
        p,q,y=[float(r[k]) for k in ['archived_probability','market_no_vig_decisive','repaired_outcome']]
        if not all(math.isfinite(v) for v in [p,q,y]) or not 0<p<1 or not 0<q<1 or y not in [0,1]:raise ValueError('invalid frozen probability/outcome')
        if r['test_year']!=r['game_key'].split('|')[0]:raise ValueError('year/key conflict')
        out[r['game_key']].append([(p-y)**2,(q-y)**2,-(y*math.log(p)+(1-y)*math.log1p(-p)),-(y*math.log(q)+(1-y)*math.log1p(-q))])
    if not out:raise ValueError('empty cohort')
    return out

def means(g):
    values=np.array([np.mean(v,axis=0) for v in g.values()]);sizes=np.array([len(v) for v in g.values()])
    def named(a):
        d=dict(zip(NAMES,map(float,a)));d['brier_delta_model_minus_market']=d['model_brier']-d['market_brier'];d['logloss_delta_model_minus_market']=d['model_logloss']-d['market_logloss'];return d
    return dict(records=int(sizes.sum()),original_keys=len(g),equal_key=named(values.mean(axis=0)),equal_record=named(np.average(values,axis=0,weights=sizes))),values,sizes

def evaluate(rows,replicates=5000,seed=20261230):
    g=groups(rows);result,values,sizes=means(g);rng=np.random.default_rng(seed)
    delta=values[:,[0,2]]-values[:,[1,3]]
    primary=[];record=[]
    for start in range(0,replicates,250):
        ix=rng.integers(0,len(g),size=(min(250,replicates-start),len(g)))
        primary.extend(delta[ix].mean(axis=1).tolist())
        record.extend(((delta[ix]*sizes[ix,None]).sum(axis=1)/sizes[ix].sum(axis=1)[:,None]).tolist())
    for name,samples in [('equal_key',primary),('equal_record',record)]:
        bounds=np.quantile(samples,[.025,.975],axis=0)
        result[name]['descriptive_brier_delta_95']=bounds[:,0].tolist();result[name]['descriptive_logloss_delta_95']=bounds[:,1].tolist()
    byyear={}
    for year in sorted({r['test_year'] for r in rows}):byyear[year]=means(groups([r for r in rows if r['test_year']==year]))[0]
    result.update(byyear=byyear,bootstrap_replicates=replicates,bootstrap_seed=seed,
        bootstrap_unit='original season/week/team key; descriptive exchangeability assumption',
        interpretation='Retrospective fixed-cohort paired errors; unknown training overlap and temporal/source dependence. No untouched-holdout or promotion certification.')
    return result

if __name__=='__main__':
    rows=load_cohort(sys.argv[1]);r=evaluate(rows);r['frozen_cohort_sha256']=PIN
    Path(sys.argv[2]).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
