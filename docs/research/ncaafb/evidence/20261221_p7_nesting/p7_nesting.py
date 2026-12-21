"""Stored ML/spread event nesting; no model reconstruction or probability repair."""
import argparse,csv,json,hashlib,math,statistics
from collections import Counter,defaultdict
from pathlib import Path
TOL=1e-10
def require(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def vector(r,p):
 v=[float(r[p+'_p_'+k]) for k in ['win','push','loss']]
 require(all(math.isfinite(x) and 0<=x<=1 for x in v) and abs(sum(v)-1)<TOL,'Invalid vector')
 return v
def slack(ml,sp,h):
 """Necessary nested-event slack in probability units. Positive is feasible."""
 if h>0:return sp[0]-ml[0]-ml[1]
 if h<0:return ml[0]-sp[0]-sp[1]
 return -max(abs(a-b) for a,b in zip(ml,sp))
def summarize(rows):
 groups=defaultdict(dict)
 for r in rows:
  if r['market'] not in ['Moneyline','Spread'] or r['side']!='Away':continue
  require(r['market'] not in groups[r['event_id']],'Duplicate canonical row');groups[r['event_id']][r['market']]=r
 records=[]
 for event,g in sorted(groups.items()):
  require(set(g)=={'Moneyline','Spread'},'Incomplete canonical pair');ml=g['Moneyline'];sp=g['Spread'];h=float(sp['line']);require(math.isfinite(h),'Invalid handicap')
  for field in ['start_utc','quote_as_of_utc','candidate_score_utc','candidate','capture','feature_cutoff']:
   require(ml[field]==sp[field],'Cross-market identity/clock mismatch')
  row={'event_id':event,'matchup':sp['matchup'],'away_handicap':h,'line_sign':'positive' if h>0 else 'negative' if h<0 else 'zero','line_type':'integer' if h.is_integer() else 'half' if (2*h).is_integer() else 'other'}
  for state in ['raw','cal']:
   a=vector(ml,state);b=vector(sp,state);s=slack(a,b,h);row[state+'_slack_pp']=s*100;row[state+'_violation']=s < -TOL
   row[state+'_ml_win_pp']=a[0]*100;row[state+'_spread_win_pp']=b[0]*100;row[state+'_spread_push_pp']=b[1]*100
  records.append(row)
 require(records,'No canonical pairs')
 result={'event_ids':len(records),'canonical_contracts':len(records)*2,'line_sign_counts':dict(Counter(r['line_sign'] for r in records)),'line_type_counts':dict(Counter(r['line_type'] for r in records)),'tolerance_probability_units':TOL,'states':{}}
 for state in ['raw','cal']:
  ss=[r[state+'_slack_pp'] for r in records];result['states'][state]={'violating_games':sum(r[state+'_violation'] for r in records),'min_slack_pp':min(ss),'median_slack_pp':statistics.median(ss),'mean_slack_pp':statistics.mean(ss),'max_slack_pp':max(ss),'tightest_game':min(records,key=lambda r:r[state+'_slack_pp']),
  'by_sign':{sign:{'games':sum(r['line_sign']==sign for r in records),'violations':sum(r['line_sign']==sign and r[state+'_violation'] for r in records),'min_slack_pp':min(r[state+'_slack_pp'] for r in records if r['line_sign']==sign)} for sign in sorted({r['line_sign'] for r in records})}}
 result['new_violations_after_calibration']=sum(not r['raw_violation'] and r['cal_violation'] for r in records);result['resolved_violations_after_calibration']=sum(r['raw_violation'] and not r['cal_violation'] for r in records)
 result['records']=records;return result
def audit(root='new_sources/phase7'):
 p=Path(root);require(sha(p/'lock.json')=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','Lock hash');lock=json.loads((p/'lock.json').read_text());require(sha(p/'forward.csv')==lock['hashes']['forward.csv'],'Forward hash')
 with (p/'forward.csv').open(encoding='utf-8-sig') as f:rs=list(csv.DictReader(f))
 require(len(rs)==lock['sides'] and all(r['candidate']==lock['version'] and r['production']=='NO' for r in rs),'Release/population')
 out=summarize(rs);require(out['event_ids']==lock['events'],'Event coverage');out.update({'analysis':'N20-3b5 ML/spread nesting','candidate':lock['version'],'forward_sha256':sha(p/'forward.csv'),'new_outcome_games':0,'prospective_admissions':0,'model_fits':0,'scope':'Necessary event-nesting only; not integer-lattice, ML/totals joint feasibility or accuracy validation.'});return out
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--root',default='new_sources/phase7');a.add_argument('--output',required=True);x=a.parse_args();r=audit(x.root)
 with open(x.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
