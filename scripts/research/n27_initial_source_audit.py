"""Initial review tables and first saved source binding, without forecast replay."""
import argparse,csv,io,json,hashlib
from pathlib import Path
from zipfile import ZipFile
from n27_source_screen import index,event_check,clock

def sha(b):return hashlib.sha256(b).hexdigest()
def checked(path,pin):
 b=Path(path).read_bytes()
 if sha(b)!=pin:raise ValueError('Hash mismatch')
 return b

def bind_table(rows,roster,state,evidence=None):
 t=index(rows,'espn_id')
 if set(t)!=set(roster) or len(t)!=34:raise ValueError('Wrong roster')
 for eid,r in t.items():
  if r['matchup']!=roster[eid]['matchup'] or r['state']!=state:raise ValueError('Identity/state conflict')
  if evidence is not None and r['evidence']!=evidence:raise ValueError('Wrong source pointer')
 return dict(rows=len(rows),matched_ids=len(t),matched_names=len(t),state=state,
             participant_start_columns_present=any(k in rows[0] for k in ('away_id','home_id','start_utc')))

def audit(package,initial,first,receipt,sources,body,initial_review,first_review):
 checked(package,'723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5')
 ir=json.loads(checked(initial_review,'0c7065ae8c768c59a44477970361b7efa1e150fd9e2767892402f33dc2656a17'))
 fr=json.loads(checked(first_review,'6caed8e0339d9e7b3864119c97d57417a0837c6b0041692931f50f1deacc1d52'))
 ib=checked(initial,ir['hashes']['games.csv']);fb=checked(first,fr['hashes']['games.csv'])
 rb=checked(receipt,fr['observations'][0]['receipt']);rec=json.loads(rb)
 sb=checked(sources,rec['files']['sources.json']);src=json.loads(sb)['espn_bowls.json']
 eb=checked(body,rec['files']['espn_bowls.json'])
 if sha(eb)!=src['sha256'] or sha(eb)!=fr['observations'][0]['sha256']:raise ValueError('Body reference conflict')
 if not clock(src['observed'])==clock(rec['observed'])==clock(fr['observations'][0]['observed']):raise ValueError('Observation conflict')
 with ZipFile(package) as z:
  lb=z.read('data/p7/lock.json')
  if sha(lb)!=ir['lock'] or sha(lb)!=fr['lock']:raise ValueError('Lock mismatch')
  lock=json.loads(lb);fw=z.read('data/p7/forward.csv')
  if sha(fw)!=lock['hashes']['forward.csv']:raise ValueError('Frozen forward mismatch')
  f=list(csv.DictReader(io.StringIO(fw.decode('utf-8-sig'))))
 roster={r['espn_id']:r for r in f}
 if len(f)!=204 or len(roster)!=34:raise ValueError('Frozen coverage')
 a=bind_table(list(csv.DictReader(io.StringIO(ib.decode('utf-8-sig')))),roster,'AWAITING_NEW_SNAPSHOT')
 b=bind_table(list(csv.DictReader(io.StringIO(fb.decode('utf-8-sig')))),roster,'PENDING','20261220T045207Z_e6b16565')
 es=json.loads(eb)['events'];events=index(es,'id');checks=[]
 for eid,r in roster.items():
  if eid not in events:raise ValueError('Source missing game')
  v=event_check(r,events[eid])
  if v['start_changes'] or v['final']:raise ValueError('Initial source conflicts with pending cohort')
  checks.append(dict(espn_id=eid,event_date=events[eid]['date'],**v))
 earliest=min(clock(r['start_utc']) for r in roster.values())
 if not clock(lock['sealed'])<clock(src['observed'])<=clock(rec['score_utc'])<=clock(fr['checked'])<earliest:raise ValueError('Declared chronology conflict')
 return dict(night='2026-12-27',item='N27-2a',run='20261220T045207Z_e6b16565',source_files=[dict(name=n,bytes=len(v),sha256=sha(v)) for n,v in [('initial_games',ib),('first_games',fb),('receipt',rb),('manifest',sb),('body',eb)]],
             initial_table=a,first_table=b,source_events=len(es),source_final_events=sum(e['status']['type']['completed'] for e in es),
             roster_participant_matches=34,roster_start_matches=34,roster_final_events=0,checks=checks,
             declared_chronology=dict(lock_sealed=lock['sealed'],source_observed=src['observed'],run_score=rec['score_utc'],review_checked=fr['checked'],first_roster_start=earliest.isoformat()),
             quarantine_game_earlier_start=events['401874411']['date'],archive_index_listed=False,independent_possession_verified=False,
             new_outcomes_admitted=0,new_probabilities_or_performance=False)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('package','initial','first','receipt','sources','body','initial-review','first-review','output'):p.add_argument('--'+k,required=True)
 a=p.parse_args();r=audit(a.package,a.initial,a.first,a.receipt,a.sources,a.body,a.initial_review,a.first_review);Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps({k:v for k,v in r.items() if k!='checks'},indent=2))
