"""Stored linear-equation contribution audit. No new probability forecasts."""
import argparse,csv,hashlib,json,math,statistics
from pathlib import Path
TOL=1e-12
def require(x,msg):
    if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def readcsv(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def logit(p):
    p=float(p);require(math.isfinite(p) and 0<p<1,'Stored probability domain');return math.log(p)-math.log1p(-p)
def sign(x):return 0 if abs(x)<=TOL else 1 if x>0 else -1
def terms(srs,signal,coefficients):
    a,b=coefficients[0]*srs,coefficients[1]*signal;t=a+b
    return {'srs':a,'trend':b,'total':t,'trend_opposes_srs':sign(a)*sign(b)==-1,'trend_dominates':abs(b)>abs(a)+TOL,'direction_reversal':sign(a)*sign(t)==-1}
def summary(rows):
    return {'n':len(rows),'mean_abs_srs':statistics.mean(abs(r['srs']) for r in rows),'mean_abs_trend':statistics.mean(abs(r['trend']) for r in rows),'median_abs_trend':statistics.median(abs(r['trend']) for r in rows),'max_abs_trend':max(abs(r['trend']) for r in rows),'trend_opposes_srs':sum(r['trend_opposes_srs'] for r in rows),'trend_dominates':sum(r['trend_dominates'] for r in rows),'direction_reversals':sum(r['direction_reversal'] for r in rows)}
def analyze(forward,excluded,params,training):
    require(len({r['espn_id'] for r in forward})==len(forward),'Duplicate forecast')
    require(not({r['espn_id'] for r in forward}&{r['espn_id'] for r in excluded}),'Excluded overlap')
    require(all(r['status']=='FORECAST' and r['production']=='NO' and r['release']==params['version'] for r in forward),'Forward authority/state')
    require(all(r['status']=='BLOCKED_REPEAT_POSTSEASON' and not r.get('active_win') for r in excluded),'Excluded state')
    records=[];residuals=[];deltas=[]
    for r in forward:
        features={k:float(r[k]) for k in ['srs','slope','active']};require(all(math.isfinite(v) for v in features.values()),'Feature domain')
        models={}
        for name,signal in [('r1',features['slope']),('strength',0.),('active',features['active'])]:
            coef=params['models'][name];margin=terms(features['srs'],signal,coef['margin']);eta=terms(features['srs'],signal,coef['win'])
            me=abs(margin['total']-float(r[name+'_margin']));le=abs(eta['total']-logit(r[name+'_win']));require(me<1e-10 and le<1e-10,'Stored equation mismatch');residuals.append((me,le));models[name]={'margin':margin,'logit':eta}
        ar=params['models']['active'];br=params['models']['r1'];delta={}
        for equation,key in [('margin','margin'),('logit','win')]:
            a=(ar[key][0]-br[key][0])*features['srs'];b=ar[key][1]*features['active'];c=-br[key][1]*features['slope'];observed=models['active'][equation]['total']-models['r1'][equation]['total']
            require(abs(a+b+c-observed)<1e-12,'Delta decomposition')
            delta[equation]={'srs_coefficient_change':a,'active_trend':b,'removed_r1_trend':c,'total':observed}
        support=[k for k,v in features.items() if v<training['feature_distributions'][k]['training']['min'] or v>training['feature_distributions'][k]['training']['max']]
        records.append({'espn_id':r['espn_id'],'matchup':r['matchup'],'original_gate':r['pp_reference'],'models':models,'active_minus_r1':delta,'outside_training_range':support})
        deltas.append(delta)
    sums={name:{eq:summary([r['models'][name][eq] for r in records]) for eq in ['margin','logit']} for name in ['r1','strength','active']}
    decomposition={eq:{k:statistics.mean(abs(d[eq][k]) for d in deltas) for k in ['srs_coefficient_change','active_trend','removed_r1_trend','total']} for eq in ['margin','logit']}
    return {'forward_games':len(records),'excluded_games':len(excluded),'equation_cells_checked':len(residuals)*2,'max_margin_residual':max(x[0] for x in residuals),'max_logit_residual':max(x[1] for x in residuals),'contribution_summaries':sums,'active_minus_r1_mean_absolute_terms':decomposition,
      'support_exceptions':[{'espn_id':r['espn_id'],'matchup':r['matchup'],'features':r['outside_training_range']} for r in records if r['outside_training_range']],
      'original_below_z_rows':sum(r['pp_reference']=='BELOW_Z' for r in forward),'records':records}
def audit():
    root=Path('forward_originals');b=(root/'receipt.json').read_bytes();require(sha(b)=='9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17','Receipt pin');receipt=json.loads(b)
    for name in ['forward.csv','excluded.csv','parameters.json']:require(sha((root/name).read_bytes())==receipt['files'][name],'Payload pin')
    b=Path('contribution_training_summary.json').read_bytes();require(sha(b)=='5b7fa12c3a067c1de7bcce9d8154b8d974994a63c3fe39b4e9116b7985a8be64','Training summary pin');training=json.loads(b)
    params=json.loads((root/'parameters.json').read_bytes());require(params['version']==receipt['version'] and params['production']=='NO','Model identity')
    result=analyze(readcsv(root/'forward.csv'),readcsv(root/'excluded.csv'),params,training)
    result.update(analysis='N21-3a stored SRS/trend contribution audit',release=params['version'],feature_cutoff=receipt['feature_cutoff'],sealed=receipt['sealed'],new_probabilities=0,predictive_coefficients_fit=0,new_outcome_games=0,prospective_admissions=0,
      limits=['Algebraic equation contributions, not causal feature effects or predictive importance.',
      'Mean absolute delta components are not additive because of signs and cancellation.',
      'No new probabilities, counterfactual forecasts, outcome scoring or eligibility changes.',
      'Univariate range flags do not establish joint support, calibration or reliability.'])
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    with open(a.output,'x') as f:json.dump(audit(),f,indent=2,sort_keys=True);f.write('\n')
