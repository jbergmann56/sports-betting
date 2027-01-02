"""Read-only pinned NBA chronology audit; returns aggregate metadata only."""
import csv,io,json,hashlib,sqlite3
from datetime import datetime,timezone
from pathlib import Path

def utc(s):
 d=datetime.fromisoformat(s.replace('Z','+00:00'))
 if d.tzinfo is None: raise ValueError('Naive timestamp')
 return d.astimezone(timezone.utc)

def audit(path):
 c=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True);c.row_factory=sqlite3.Row
 pins=set()
 def src(run,name):
  row=c.execute('select source_sha256 from md_run_inputs where run_id=? and stage_path=?',(run,name)).fetchone()
  if row is None:return None
  h=row[0];b=b''.join(r[0] for r in c.execute('select data from md_source_file_chunks where sha256=? order by chunk_no',(h,)))
  if hashlib.sha256(b).hexdigest()!=h:raise ValueError('Pin mismatch')
  pins.add(h);return b
 def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
 selected={};observations=0
 for run in sorted(c.execute("select run_id,input_cutoff_utc from md_model_runs where sport='NBA'").fetchall(),key=lambda r:(utc(r['input_cutoff_utc']),r['run_id'])):
  a=src(run['run_id'],'forecasts.csv');b=src(run['run_id'],'forecasts_r3.csv')
  if a is None or b is None:continue
  aa=rows(a);bb=rows(b);key=lambda x:(x['Date'],x['Away'],x['Home'])
  paired={key(x) for x in aa}&{key(x) for x in bb};observations+=len(paired)
  for k in paired:selected.setdefault(k,(run['run_id'],[x for x in aa+bb if key(x)==k]))
 result=[]
 for run in sorted({v[0] for v in selected.values()}):
  m=json.loads(src(run,'manifest.json'));q=src(run,'inputs/capture_quotes.csv');games=[(k,v[1]) for k,v in selected.items() if v[0]==run]
  count=dict(run_id=run,games=len(games),missing_capture=0,matched_games=0,recorded_order_pass=0,attempt_metadata_games=0,attempt_body_hash_present_games=0,forecast_timestamp_pass=0,forecast_pregame_pass=0,history_prior_games=0)
  for k,forecasts in games:
   if m['inputs']['history']['last_date']<k[0]:count['history_prior_games']+=1
   if q is None:count['missing_capture']+=1;continue
   matches=[x for x in rows(q) if x['sport']=='NBA' and x['description']==k[1]+' @ '+k[2] and x['physical_game']=='1' and x['live']=='0']
   if not matches:continue
   starts={utc(x['start_utc']) for x in matches}
   if len(starts)!=1:continue
   count['matched_games']+=1;start=next(iter(starts));finish=utc(m['finished_utc']);begin=utc(m['started_utc'])
   if all(utc(x['snapshot_as_of_utc'])<=begin<=finish<start for x in matches):count['recorded_order_pass']+=1
   if all(begin<=utc(x['Frozen_UTC'])<start for x in forecasts):count['forecast_pregame_pass']+=1
   if all(begin<=utc(x['Frozen_UTC'])<=finish<start for x in forecasts):count['forecast_timestamp_pass']+=1
   attempts=[c.execute('select * from fetch_attempts where attempt_id=?',(x['source_attempt_id'],)).fetchone() for x in matches]
   if all(a is not None for a in attempts):
    count['attempt_metadata_games']+=1
    if all(a['body_sha256'] and a['body_bytes']>0 for a in attempts):count['attempt_body_hash_present_games']+=1
  result.append(count)
 c.close()
 return dict(observations=observations,unique_games=len(selected),repeat_observations_removed=observations-len(selected),verified_unique_source_pins=len(pins),runs=result,certified_oos=False)
