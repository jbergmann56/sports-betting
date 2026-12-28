"""Verify a later saved outcome observation without rescoring old forecasts."""
import argparse,csv,hashlib,io,json
from pathlib import Path
from datetime import datetime
from zipfile import ZipFile
from collections import Counter

def sha(b):return hashlib.sha256(b).hexdigest()
def check(b,pin):
 if sha(b)!=pin:raise ValueError('Hash mismatch')
 return b

def clock(s):
 t=datetime.fromisoformat(s.replace('Z','+00:00'))
 if t.tzinfo is None:raise ValueError('Missing timezone')
 return t

def index(items,key):
 d={}
 for r in items:
  if r[key] in d:raise ValueError('Duplicate identity')
  d[r[key]]=r
 return d

def event_check(r,e):
 c=e['competitions']
 if len(c)!=1:raise ValueError('Ambiguous competition')
 sides=index(c[0]['competitors'],'homeAway')
 if set(sides)!={'away','home'}:raise ValueError('Invalid sides')
 if any(str(sides[k]['team']['id'])!=r[k+'_id'] for k in sides):raise ValueError('Participant conflict')
 changes={k:evalue for k,evalue in [('event_date',e['date']),('competition_date',c[0].get('date')),('competition_startDate',c[0].get('startDate'))] if evalue and clock(evalue)!=clock(r['start_utc'])}
 status=e['status']['type'];final=status['completed']
 scores=None
 if final:
  if status['state']!='post' or status['name'] not in ('STATUS_FINAL','STATUS_FINAL_OVERTIME'):raise ValueError('Invalid final state')
  values=[str(sides[k]['score']) for k in ('away','home')]
  if not all(x.isdigit() for x in values):raise ValueError('Invalid score')
  scores=list(map(int,values))
  if scores[0]==scores[1]:raise ValueError('Tied final')
 return dict(final=bool(final),start_changes=changes,scores=scores)

def audit(package,prior_path,receipt_path,sources_path,body_path,archive_path):
 pb=check(Path(package).read_bytes(),'723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5')
 bb=check(Path(prior_path).read_bytes(),'4556914f84f827cecde11cf52f352abac1eeb12116bba6d7e4fdc4139ddf39a2')
 rb=check(Path(receipt_path).read_bytes(),'dfa3129e38120e3cfbf22324c5a59f0e9d2cfffb9ab8e39f03a220a50b43475e')
 sb=Path(sources_path).read_bytes();eb=Path(body_path).read_bytes();ab=Path(archive_path).read_bytes()
 rec=json.loads(rb);src=json.loads(check(sb,rec['files']['sources.json']));check(eb,rec['files']['espn_bowls.json'])
 if sha(eb)!=src['espn_bowls.json']['sha256']:raise ValueError('Source/body mismatch')
 archive=json.loads(ab);files=index(archive['files'],'path')
 for path,b in [('run_receipt.json',rb),('sources.json',sb),('espn_bowls.json',eb)]:
  if files[path]['sha256']!=sha(b) or files[path]['bytes']!=len(b):raise ValueError('Archive binding mismatch')
 observed=src['espn_bowls.json']['observed']
 if not clock(observed)==clock(rec['observed'])<=clock(rec['score_utc'])<=clock(archive['sealed_utc']):raise ValueError('Chronology mismatch')
 prior=json.loads(bb);events=json.loads(eb)['events'];byid=index(events,'id')
 with ZipFile(io.BytesIO(pb)) as z:
  lb=check(z.read('data/p7/lock.json'),'c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b');lock=json.loads(lb)
  forward=check(z.read('data/p7/forward.csv'),lock['hashes']['forward.csv']);rows=list(csv.DictReader(io.StringIO(forward.decode('utf-8-sig'))))
 roster={r['espn_id']:r for r in rows};ds=index(prior['dispositions'],'espn_id')
 if len(rows)!=204 or len(roster)!=34 or set(roster)!=set(ds):raise ValueError('Wrong roster')
 checks=[];new=[]
 for eid,r in roster.items():
  if eid not in byid:raise ValueError('Missing roster ID')
  d=ds[eid];v=event_check(r,byid[eid])
  if d['state']=='FINAL':
   if not v['final'] or v['scores']!=[d['away'],d['home']] or v['start_changes']:raise ValueError('Prior final regression/conflict')
  if d['state']=='PENDING' and v['final']:
   if not v['start_changes'] and clock(lock['sealed'])<clock(r['start_utc'])<clock(observed):new.append(eid)
  checks.append(dict(espn_id=eid,prior_state=d['state'],**v))
 return dict(night='2026-12-27',item='N27-3a',run='20261226T133003Z_a75c6d95',
  selected_sources=[dict(name=n,bytes=len(b),sha256=sha(b)) for n,b in [('receipt',rb),('sources',sb),('body',eb),('archive',ab)]],archive_entries=len(files),selected_archive_bindings=3,
  observed=observed,score_utc=rec['score_utc'],sealed_utc=archive['sealed_utc'],source_url=src['espn_bowls.json']['url'],source_events=len(events),source_final_events=sum(e['status']['type']['completed'] for e in events),
  roster_games=len(roster),roster_final_observations=sum(x['final'] for x in checks),prior_admitted_final_matches=sum(x['prior_state']=='FINAL' for x in checks),
  prior_disposition_counts=dict(Counter(d['state'] for d in ds.values())),new_eligible_final_ids=new,start_changed_games=[x for x in checks if x['start_changes']],checks=checks,
  new_performance_computed=False,old_forecasts_rescored=0,independent_pregame_possession_verified=False)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('package','prior','receipt','sources','body','archive','output'):p.add_argument('--'+k,required=True)
 a=p.parse_args();r=audit(a.package,a.prior,a.receipt,a.sources,a.body,a.archive);Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps({k:v for k,v in r.items() if k!='checks'},indent=2))
