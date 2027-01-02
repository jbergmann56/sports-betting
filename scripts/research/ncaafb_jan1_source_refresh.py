"""Later original-source crosswalk; never scores or admits probabilities."""
import csv, hashlib, json
from collections import Counter
from datetime import datetime
from pathlib import Path

PINS = {'run_receipt.json':'5f30a37f830ff8cc46f463514ecdfcd11d8bf746e4a6d781e7d7226905f9c3bb',
 'sources.json':'3b68a2c6286afcc7564f774f5ea40842e1078834bf73ca42ef5f5801bf9c3c8c',
 'espn_bowls.json':'e001c67ff10244aee12e8be00a8151bf4515069ad44b0cc8c011187aed5a58c1'}
def sha(b): return hashlib.sha256(b).hexdigest()
def require(c,m):
 if not c: raise ValueError(m)
def clock(s): return datetime.fromisoformat(s.replace('Z','+00:00'))
def index(rows,key):
 d={r[key]:r for r in rows};require(len(d)==len(rows),'duplicate '+key);return d
def audit(bundle, review, games, grades, forward, prior):
 for n,h in PINS.items(): require(sha(bundle[n])==h,'original pin '+n)
 rec,src,body=(json.loads(bundle[n]) for n in PINS)
 s=src['espn_bowls.json'];r=review['sources'][-1]
 require(rec['files']['sources.json']==sha(bundle['sources.json']),'manifest chain')
 require(rec['files']['espn_bowls.json']==s['sha256']==sha(bundle['espn_bowls.json'])==r['sha256'],'body chain')
 require(r['receipt']==sha(bundle['run_receipt.json']) and r['run']=='20261231T051418Z_693bd369','review receipt binding')
 require(s['url']==r['url'] and s['observed']==r['observed']==rec['observed'],'source URL/clock binding')
 require(clock(s['observed'])<clock(rec['score_utc'])<clock(review['checked']),'chronology order')
 require(review['version']=='NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220' and review['production']=='NO','review release')
 f={r['espn_id']:r for r in forward};require(len(f)==34,'frozen count')
 # Repeated market rows must agree before reducing to event identity.
 require(all(all(row[k]==f[row['espn_id']][k] for k in ['away_id','home_id','start_utc']) for row in forward),'frozen identity conflict')
 g=index(games,'espn_id');q=index(grades,'espn_id')
 require(len(g)==31 and set(g)<=set(f),'review roster')
 require(dict(Counter(x['state'] for x in games))==review['states'],'review states')
 require(set(q)=={k for k,v in g.items() if v['state']=='FINAL'},'grade/final IDs')
 events=index(body['events'],'id');require(set(f)<=set(events),'missing frozen source event')
 old=index(prior['dispositions'],'espn_id');require(set(old)==set(f),'prior frozen population')
 out=[];new=[];quarantine=[];unchanged=0
 for eid,row in f.items():
  e=events[eid];require(len(e['competitions'])==1,'competition ambiguity')
  competitors=e['competitions'][0]['competitors'];c=index(competitors,'homeAway')
  require(set(c)=={'away','home'},'source side ambiguity')
  require(all(str(c[k]['team']['id'])==row[k+'_id'] for k in c),'source participant conflict')
  d={'espn_id':eid,'matchup':row['matchup'],'frozen_start':row['start_utc'],'source_start':e['date']}
  if clock(e['date'])!=clock(row['start_utc']):
   d['state']='QUARANTINED';quarantine.append(eid)
  else:
   t=e['status']['type'];final=t['completed'] and t['state']=='post' and t['name'] in ['STATUS_FINAL','STATUS_FINAL_OVERTIME']
   d['state']='FINAL' if final else 'PENDING'
   if final:
    for k in c:
     score=str(c[k]['score']);require(score.isdigit(),'invalid final score');d[k]=int(score)
    if old[eid]['state']!='FINAL':new.append(eid)
  if old[eid]['state']=='FINAL':
   require(d['state']=='FINAL','prior final regressed')
   require(all(d[k]==old[eid][k] for k in ['away','home']),'prior final score conflict');unchanged+=1
  if eid in q:require(d['state']=='FINAL' and float(q[eid]['margin'])==d['away']-d['home'],'grade margin conflict')
  if eid in g:require(g[eid]['state']=={'QUARANTINED':'IDENTITY_OR_START_CHANGED'}.get(d['state'],d['state']),'review/source state conflict')
  out.append(d)
 return {'night':'2027-01-01','slot':'23:00','source_chain_verified':True,'observed':s['observed'],'source_url':s['url'],
  'original_hashes':{n:{'bytes':len(bundle[n]),'sha256':sha(bundle[n])} for n in PINS},'source_event_count':len(events),
  'frozen_ids':len(f),'participant_matches':len(f),'start_matches':len(f)-len(quarantine),'quarantined_ids':sorted(quarantine),
  'coverage':dict(Counter(x['state'] for x in out)),'active_review_coverage':dict(Counter(x['state'] for x in games)),
  'prior_final_scores_unchanged':unchanged,'review_grade_margins_verified':len(q),'new_final_ids':sorted(new),
  'review_omitted_ids':sorted(set(f)-set(g)),'dispositions':sorted(out,key=lambda x:x['espn_id']),
  'admissions':0,'probabilities_rescored':0,'fits':0,'bootstrap_replays':0,'authority_changed':False,
  'evidence_class':'original archived source refresh crosswalk; no independent pregame possession certification'}
def inputs():
 from scripts.research.ncaafb_jan1_review_inventory import inputs as review_inputs
 review,gb,qb,_,_=review_inputs()
 parse=lambda b:list(csv.DictReader(b.decode('utf-8-sig').splitlines()))
 fb=Path('r23raw/forward.csv').read_bytes();require(sha(fb)=='4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9','forward pin')
 # Forward has three market rows per ID, intentionally retained for conflict checks.
 forward=parse(fb)
 pb=Path('docs/research/ncaafb/evidence/seven_final_increment_20270101_0000.json').read_bytes()
 require(sha(pb)=='f881e90aced600927e67d0dd65f5bf7c414af163ad685603512a9ae7719b0ce4','prior checkpoint pin')
 prior=json.loads(pb)
 return {n:(Path('n01_source')/n).read_bytes() for n in PINS},review,parse(gb),parse(qb),forward,prior
if __name__=='__main__':
 result=audit(*inputs());Path('docs/research/ncaafb/evidence/jan1_source_refresh_20270101_2300.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='dispositions'},indent=2))
