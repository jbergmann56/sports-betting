"""Necessary integer-score and push-support diagnostics, without scoring a model."""
import argparse,csv,hashlib,json,math,statistics
from pathlib import Path
from collections import defaultdict
TOL=1e-10
def require(x,msg):
 if not x:raise ValueError(msg)
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def valid_score(m,t):
 return all(math.isfinite(x) and float(x).is_integer() for x in (m,t)) and m!=0 and t>=abs(m) and (m+t)%2==0
def integer_identity(ml,sp,h):
 if h==-1:return ml[0]-sp[0]-sp[1]
 if h==1:return sp[0]-ml[0]-ml[1]
 if h==-.5:return sp[0]-ml[0]
 if h==.5:return sp[0]-ml[0]-ml[1]
 if h==0:return max(abs(a-b) for a,b in zip(ml,sp))
 return None
def vector(r,state):
 v=[float(r[state+'_p_'+k]) for k in ['win','push','loss']]
 require(all(math.isfinite(x) and 0<=x<=1 for x in v) and abs(sum(v)-1)<TOL,'Invalid vector');return v
def summarize(support,rs):
 require(support and all(valid_score(float(r[5]),float(r[6])) for r in support),'Invalid integer score support')
 margins={float(r[5]) for r in support}|{-float(r[5]) for r in support};totals={float(r[6]) for r in support}
 groups=defaultdict(dict)
 for r in rs:
  canonical={'Moneyline':'Away','Spread':'Away','Total':'Over'}
  if r['side']!=canonical.get(r['market']):continue
  require(r['market'] not in groups[r['event_id']],'Duplicate canonical contract');groups[r['event_id']][r['market']]=r
 results={};identities=[]
 for market in ['Moneyline','Spread','Total']:
  result={'games':0,'integer_lines':0,'half_lines':0,'states':{s:{'zero_push_required':0,'zero_push_violations':0,'positive_push_rows':0,'integer_push_pp':[]} for s in ['raw','cal']}}
  for event,g in groups.items():
   require(set(g)=={'Moneyline','Spread','Total'},'Incomplete canonical markets');r=g[market];h=None if market=='Moneyline' else float(r['line']);result['games']+=1
   if h is not None:require(math.isfinite(h) and (2*h).is_integer(),'Non-half-grid line')
   if h is not None:result['integer_lines' if h.is_integer() else 'half_lines']+=1
   possible=False if market=='Moneyline' else (-h in margins if market=='Spread' else h in totals)
   for state in ['raw','cal']:
    v=vector(r,state);push=v[1];s=result['states'][state]
    if not possible:s['zero_push_required']+=1;s['zero_push_violations']+=int(push>TOL)
    s['positive_push_rows']+=int(push>TOL)
    if h is not None and h.is_integer():s['integer_push_pp'].append(push*100)
   if market=='Spread':
    for state in ['raw','cal']:
     residual=integer_identity(vector(g['Moneyline'],state),vector(r,state),h)
     if residual is not None:identities.append({'event_id':event,'matchup':r['matchup'],'state':state,'away_handicap':h,'residual_pp':residual*100,'violates':abs(residual)>TOL})
  for state in ['raw','cal']:
   values=result['states'][state].pop('integer_push_pp');result['states'][state]['integer_push_summary_pp']={'min':min(values),'median':statistics.median(values),'max':max(values)} if values else None
  results[market]=result
 return {'support_games':len(support),'support_score_checks_passed':len(support),'event_ids':len(groups),'canonical_contracts':len(groups)*3,'markets':results,'boundary_identities':identities,'boundary_identity_violations':sum(r['violates'] for r in identities),'tolerance_probability_units':TOL}
def audit():
 p=Path('new_sources/phase7');lock=read(p/'lock.json');require(sha(p/'lock.json')=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','Lock hash');require(sha(p/'forward.csv')==lock['hashes']['forward.csv'],'Forward hash')
 model=Path('dependencies/p6verified_model.json');require(sha(model)==lock['phase6_sha256'],'Model hash');m=read(model)
 with (p/'forward.csv').open(encoding='utf-8-sig') as f:rs=list(csv.DictReader(f))
 require(len(rs)==lock['sides'] and all(r['candidate']==lock['version'] and r['production']=='NO' for r in rs),'Release/population')
 r=summarize(m['support'],rs);require(r['event_ids']==lock['events'],'Event population');r.update({'analysis':'N20-3b7 integer-score and push support','candidate':lock['version'],'model_sha256':sha(model),'forward_sha256':sha(p/'forward.csv'),'new_outcome_games':0,'prospective_admissions':0,'models_fit':0,'source_modules_executed':False,'scope':'Necessary support/identity checks only; not full joint feasibility or predictive validation.'});return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();r=audit()
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
