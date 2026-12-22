"""Reconstruct original active-training feature tuples without predictive fitting."""
import argparse,csv,hashlib,importlib.util,json,math
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
def require(x,msg):
    if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def helper():
    p=Path('forward_feature_replay.py');require(sha(p.read_bytes())=='8d448e84e6bcaeb94da499fb2c68f45a1a139a356474d846a402e4818f7a89b8','Feature helper pin')
    s=importlib.util.spec_from_file_location('audited_feature_helper',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def reconstruct(training,schedules,m):
    require(len(training)==len({r['id'] for r in training}),'Duplicate training ID')
    output=[];diffs={'srs':[],'slope':[]};masked=0;prior_count=0;systems=0
    for year in sorted({r['year'] for r in training}):
        cohort=[r for r in training if r['year']==year];schedule=schedules[year]
        require(len({r['game_id'] for r in schedule})==len(schedule),'Duplicate schedule ID')
        prior=[r for r in schedule if int(r['week'])<16];target={r['game_id']:r for r in schedule if r['week']=='16'}
        require(set(target)=={r['id'] for r in cohort},'Training target membership')
        require(all(r['completed']=='False' and not r['away_points'] and not r['home_points'] and r['actual_phase']=='postseason' for r in target.values()),'Unmasked training target')
        cutoff=m.dt(cohort[0]['cutoff']);require(all(m.dt(r['cutoff'])==cutoff for r in cohort),'Cutoff differs')
        tables={};weeks=defaultdict(list)
        for w in range(4,16):
            tables[w]=m.ratings([r for r in prior if int(r['week'])<=w],cutoff);systems+=1
            played={r[k] for r in prior if int(r['week'])==w for k in ['a','h']}
            for t in played:
                if t in tables[w]:weeks[t].append(w)
        masked+=len(target);prior_count+=len(prior)
        for r in cohort:
            g=target[r['id']];require(m.dt(g['start_date'])==m.dt(r['start']) and m.dt(r['start'])>cutoff,'Training start/cutoff')
            require(g['neutral_site'] in ['True','False'],'Unknown venue');a,h=g['a'],g['h']
            srs=tables[15][a]-tables[15][h]-(0 if g['neutral_site']=='True' else 2.5)
            slope=m.trend([tables[w][a] for w in range(12,16)])-m.trend([tables[w][h] for w in range(12,16)])
            active=m.trend([tables[w][a] for w in weeks[a]])-m.trend([tables[w][h] for w in weeks[h]])
            for k,v in [('srs',srs),('slope',slope)]:diffs[k].append(abs(v-float(r[k])));require(diffs[k][-1]<1e-8,'Inherited feature drift')
            output.append({'year':year,'id':r['id'],'start':r['start'],'cutoff':r['cutoff'],
              'srs':float(r['srs']),'slope':float(r['slope']),'active':active,
              'away_weeks':'/'.join(map(str,weeks[a][-4:])),'home_weeks':'/'.join(map(str,weeks[h][-4:])),
              'margin':float(r['margin']),'total':float(r['total']),'pfpa':float(r['pfpa'])})
    byid={r['id']:r for r in output};ordered=[byid[r['id']] for r in training]
    return ordered,{'masked_targets':masked,'prior_rows':prior_count,'rating_feature_systems':systems,'inherited_feature_max_abs_error':{k:max(v) for k,v in diffs.items()}}
def describe(values):
    v=np.array(values,dtype=float);return {'n':len(v),'mean':float(v.mean()),'sample_sd':float(v.std(ddof=1)),'min':float(v.min()),'p05':float(np.quantile(v,.05)),'median':float(np.median(v)),'p95':float(np.quantile(v,.95)),'max':float(v.max())}
def equation_residuals(x,y,margin_coef,win_coef):
    b=np.array(win_coef);p=1/(1+np.exp(-x@b))
    return {'margin_normal_equation_max_abs':float(np.max(np.abs(x.T@(x@np.array(margin_coef)-y)))),
            'ridge_logistic_gradient_max_abs':float(np.max(np.abs(x.T@(p-(y>0))+b)))}
def audit():
    m=helper();active=json.loads(Path('forward_originals/receipt.json').read_bytes());require(sha(Path('forward_originals/receipt.json').read_bytes())=='9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17','Active receipt pin')
    p=Path('training_matrix_originals');b=(p/'history_receipt.json').read_bytes();require(sha(b)==active['history'],'History receipt pin');history=json.loads(b)
    b=(p/'r1_parameters.json').read_bytes();require(sha(b)==active['r1_sha256'],'R1 parameter pin');params=json.loads(b)
    root=Path('historical_inputs');files=['training.csv']+[f'schedule_{y}.csv' for y in params['years']]
    for name in files:require(sha((root/name).read_bytes())==history['files'][name],'Original input pin')
    training=rows(root/'training.csv');matrix,checks=reconstruct(training,{str(y):rows(root/f'schedule_{y}.csv') for y in params['years']},m)
    fb=Path('forward_originals/forward.csv').read_bytes();require(sha(fb)==active['files']['forward.csv'],'Forward pin');forward=rows(Path('forward_originals/forward.csv'))
    summary={};outside={}
    for key in ['srs','slope','active']:
        train_values=[r[key] for r in matrix];fwd_values=[float(r[key]) for r in forward];summary[key]={'training':describe(train_values),'forward':describe(fwd_values)}
        outside[key]=sum(x<min(train_values) or x>max(train_values) for x in fwd_values)
    canonical=(json.dumps(matrix,separators=(',',':'),sort_keys=True,allow_nan=False)+'\n').encode()
    pb=Path('forward_originals/parameters.json').read_bytes();require(sha(pb)==active['files']['parameters.json'],'Active parameter pin');model=json.loads(pb);residuals={}
    for name,key in [('r1','slope'),('strength',None),('active','active')]:
        x=np.array([[r['srs'],r[key] if key else 0.] for r in matrix]);y=np.array([r['margin'] for r in matrix]);c=model['models'][name]
        residuals[name]=equation_residuals(x,y,c['margin'],c['win'])
    result={'analysis':'N21-2g reconstructed active training-feature matrix','release':active['version'],'training_rows':len(matrix),'forward_comparison_rows':len(forward),'years':dict(Counter(r['year'] for r in matrix)),**checks,
      'matrix_sha256_derived':sha(canonical),'matrix_kind':'DERIVED_RECONSTRUCTION_NOT_ORIGINAL_RUNTIME_RECEIPT',
      'fixed_coefficient_equation_residuals':residuals,
      'team_week_sequences':dict(Counter(r[s+'_weeks'] for r in matrix for s in ['away','home'])),
      'feature_distributions':summary,'forward_outside_training_minmax':outside,
      'calendar_active_correlation':{'training':float(np.corrcoef([r['slope'] for r in matrix],[r['active'] for r in matrix])[0,1]),'forward':float(np.corrcoef([float(r['slope']) for r in forward],[float(r['active']) for r in forward])[0,1])},
      'predictive_models_fit':0,'new_outcome_games':0,'prospective_admissions':0,
      'limits':['Derived active values are recomputed from pinned historical panels, not recovered original fit-time memory.',
      'Range and correlation diagnostics describe fixed feature populations, not predictive usefulness or calibrated support.',
      'No model coefficients estimated, no new probabilities emitted, no outcome performance calculated.']}
    return result,canonical
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--matrix',required=True);a=p.parse_args();r,b=audit()
    with open(a.matrix,'xb') as f:f.write(b)
    with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
