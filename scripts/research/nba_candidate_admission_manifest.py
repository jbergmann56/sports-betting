"""Read-only source-linked NBA candidate manifest. No outcomes or account reads."""
import csv,io,json,hashlib,sqlite3,collections
from pathlib import Path
from datetime import datetime
DB_SHA='15c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d'
def utc(v):
 d=datetime.fromisoformat(v.replace('Z','+00:00'))
 if d.tzinfo is None:raise ValueError('Naive timestamp')
 return d

def build(database):
 path=Path(database)
 if hashlib.sha256(path.read_bytes()).hexdigest()!=DB_SHA:raise ValueError('Database hash mismatch')
 c=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True);verified=set()
 def read(run,name):
  if name not in {'manifest.json','forecasts.csv','forecasts_r3.csv','features_r3.csv','features_r4.csv','inputs/capture_quotes.csv'} and not name.startswith('inputs/nba_history_through_'):raise ValueError('Source outside whitelist')
  row=c.execute('select source_sha256 from md_run_inputs where run_id=? and stage_path=?',(run,name)).fetchone()
  if row is None:return None,None
  sha=row[0];b=b''.join(x[0] for x in c.execute('select data from md_source_file_chunks where sha256=? order by chunk_no',(sha,)))
  if hashlib.sha256(b).hexdigest()!=sha:raise ValueError('Source pin mismatch')
  verified.add(sha);return b,sha
 def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
 def key(x):return tuple(x[f] for f in ['Date','Away','Home'])
 selected={};obs=0
 rr=c.execute("select run_id,input_cutoff_utc from md_model_runs where sport='NBA'").fetchall()
 for run,t in sorted(rr,key=lambda x:(utc(x[1]),x[0])):
  a,ha=read(run,'forecasts.csv');b,hb=read(run,'forecasts_r3.csv')
  if a is None or b is None:continue
  a,b=rows(a),rows(b)
  for k in {key(x) for x in a}&{key(x) for x in b}:
   obs+=1;selected.setdefault(k,(run,t,[x for x in a+b if key(x)==k],ha,hb))
 if len(selected)!=28 or obs!=59:raise ValueError('Cohort changed')
 run_cache={};out=[]
 for k,(run,t,forecasts,ha,hb) in sorted(selected.items()):
  if run not in run_cache:
   raw,hm=read(run,'manifest.json');m=json.loads(raw)
   histories=[x[0] for x in c.execute("select stage_path from md_run_inputs where run_id=? and stage_path like 'inputs/nba_history_through_%'",(run,))]
   if len(histories)!=1:raise ValueError('Ambiguous history pin')
   history,hh=read(run,histories[0]);last=max(x['date'] for x in rows(history))
   q,hq=read(run,'inputs/capture_quotes.csv')
   features={}
   for model in ['r3','r4']:
    raw,h=read(run,'features_'+model+'.csv');features[model]=(rows(raw) if raw else [],h)
   run_cache[run]=(m,hm,last,hh,rows(q) if q else [],hq,features)
  m,hm,last,hh,quotes,hq,features=run_cache[run]
  qq=[q for q in quotes if q['description']==k[1]+' @ '+k[2] and q['sport']=='NBA' and q['physical_game']=='1' and q['live']=='0']
  starts={utc(q['start_utc']) for q in qq};recorded='UNAVAILABLE_IN_PIN'
  finish_consistent=None
  if len(starts)==1:
   start=next(iter(starts));begin=utc(m['started_utc']);finish=utc(m['finished_utc'])
   passed=all(utc(q['snapshot_as_of_utc'])<=begin for q in qq) and all(begin<=utc(x['Frozen_UTC'])<start for x in forecasts)
   recorded='PASS' if passed else 'FAIL';finish_consistent=all(utc(x['Frozen_UTC'])<=finish for x in forecasts)
  fs={}
  for model,(fr,h) in features.items():
   same=[x for x in fr if key(x)==k];fs[model]={'source_sha256':h,'matching_rows':len(same),'status':'PRESENT' if len(same)==1 else 'MISSING_OR_AMBIGUOUS'}
  out.append(dict(candidate_sha256=hashlib.sha256(json.dumps(k,separators=(',',':')).encode()).hexdigest(),game_date=k[0],run_id=run,input_cutoff_utc=t,producing_commit=m['code_commit'],source_sha256=dict(manifest=hm,r4_forecasts=ha,r3_forecasts=hb,history=hh,capture=hq),history_last_date=last,history_prior_to_game=last<k[0],features=fs,recorded_quote_and_forecast_pregame=recorded,manifest_finish_contains_forecasts=finish_consistent,external_receipt_reference='night-20261218/CLOSE_0600.md; DEC8_SELECTED_RECEIPT_20261217.md' if not hq else None,retrospective_eligible=True,certified_oos=False,limitations=['EXACT_FIT_SELECTION_RECORD_UNRESOLVED','BASE_BRIDGE_PARTIAL_CORROBORATION','INDEPENDENT_CLOCK_AUTHENTICITY_UNVERIFIED']))
 c.close();ids=[x['candidate_sha256'] for x in out]
 if len(set(ids))!=28:raise ValueError('Duplicate candidate ID')
 return dict(schema_version=1,classification='RETAINED_RETROSPECTIVE_CANDIDATES_OOS_PENDING',database_sha256=DB_SHA,selection='earliest timezone-aware input_cutoff_utc,run_id paired Date/Away/Home',identity_hash_encoding='SHA256 of UTF8 json.dumps((Date,Away,Home),separators=(comma,colon))',candidate_count=28,paired_observations=59,repeated_observations_removed=31,selected_runs=len(run_cache),verified_unique_source_pins=len(verified),candidates=out)
