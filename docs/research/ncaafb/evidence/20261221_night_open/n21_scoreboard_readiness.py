"""Original scoreboard readiness for locked P7 IDs; no grading or model execution."""
import argparse,csv,hashlib,json
from pathlib import Path
from datetime import datetime
from collections import Counter
def require(x,msg):
 if not x:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def clock(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def states(locked,events,observed):
 require(len(events)==len({e['id'] for e in events}),'Duplicate scoreboard ID');by={e['id']:e for e in events};out=[]
 for key,r in sorted(locked.items()):
  if key not in by:out.append({'espn_id':key,'state':'MISSING_EVENT'});continue
  e=by[key];teams={x['homeAway']:x['id'] for x in e['competitions'][0]['competitors']}
  require(teams=={'away':r['away_id'],'home':r['home_id']},'Participant conflict')
  require(clock(e['date'])==clock(r['start_utc']),'Start conflict')
  status=e['status']['type'];state='PENDING' if status['name']!='STATUS_FINAL' or not status.get('completed') else 'FINAL_REQUIRES_REVIEW'
  if state=='FINAL_REQUIRES_REVIEW':require(clock(observed)>clock(r['start_utc']),'Final before start')
  out.append({'espn_id':key,'event_id':r['event_id'],'state':state,'source_status':status['name'],'observed_utc':observed,'start_utc':r['start_utc']})
 return out
def audit(root='n21_originals',prior='new_sources/phase7'):
 p=Path(root);q=Path(prior);require(sha(p/'run_receipt.json')=='8b29491c8bf0b6745346e8d55256ba168084e69be806031cc49deadb83eb5055','Receipt pin')
 r=read(p/'run_receipt.json');s=read(p/'sources.json');body=read(p/'espn_bowls.json')
 for name in ['sources.json','espn_bowls.json','cohort.csv']:require(sha(p/name)==r['files'][name],'Parent payload binding')
 source=s['espn_bowls.json'];require(sha(p/'espn_bowls.json')==source['sha256'],'Scoreboard source binding')
 require(sha(q/'lock.json')=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','Lock pin');lock=read(q/'lock.json');require(sha(q/'forward.csv')==lock['hashes']['forward.csv'],'Forward pin')
 with (q/'forward.csv').open(encoding='utf-8-sig') as f:rs=list(csv.DictReader(f))
 locked={}
 for row in rs:
  key=row['espn_id'];v={k:row[k] for k in ['event_id','start_utc','away_id','home_id']}
  require(key not in locked or locked[key]==v,'Conflicting locked fixture');locked[key]=v
 require(len(locked)==lock['events'] and len(rs)==lock['sides'],'Lock population')
 require(clock(lock['sealed'])<clock(source['observed'])<=clock(r['score_utc']),'Observation chronology')
 result=states(locked,body['events'],source['observed']);counts=dict(Counter(x['state'] for x in result))
 return {'analysis':'N21-2a original Dec21 scoreboard readiness','receipt_sha256':sha(p/'run_receipt.json'),'source_sha256':source['sha256'],'source_url':source['url'],'observed_utc':source['observed'],'parent_score_utc':r['score_utc'],'feature_cutoff':r['feature_cutoff'],
 'source_event_count':len(body['events']),'source_status_counts':dict(Counter(e['status']['type']['name'] for e in body['events'])),'locked_events':len(locked),'locked_contracts':len(rs),'locked_states':counts,'non_target_events':len(body['events'])-len(locked),
 'first_locked_start':min(v['start_utc'] for v in locked.values()),'last_locked_start':max(v['start_utc'] for v in locked.values()),'lead_before_first_start_seconds':(min(clock(v['start_utc']) for v in locked.values())-clock(source['observed'])).total_seconds(),
 'new_outcome_games':0,'prospective_admissions':0,'models_fit':0,'records':result,'limitation':'Original observation readiness only. Finals require separate verification; historical forecast possession remains unverified. Source is not current game status.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',default='n21_originals');p.add_argument('--prior',default='new_sources/phase7');p.add_argument('--output',required=True);a=p.parse_args();r=audit(a.root,a.prior)
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
