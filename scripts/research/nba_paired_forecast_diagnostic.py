"""Read-only frozen forecast disagreement diagnostic. No outcomes or accounts."""
import sqlite3,hashlib,csv,io,json,statistics
from pathlib import Path
from datetime import datetime

def diagnostic(database):
 c=sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro',uri=True)
 def source(r,n):
  p=c.execute('select source_sha256 from md_run_inputs where run_id=? and stage_path=?',(r,n)).fetchone()
  if p is None:return None
  b=b''.join(x[0] for x in c.execute('select data from md_source_file_chunks where sha256=? order by chunk_no',(p[0],)))
  if hashlib.sha256(b).hexdigest()!=p[0]:raise ValueError('Pin mismatch')
  return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
 fields=['Model_Home_Margin','Predicted_Total','Structural_Home_Win_P'];selected={};observations=0
 runs=c.execute("select run_id,input_cutoff_utc from md_model_runs where sport='NBA'").fetchall()
 for r,t in sorted(runs,key=lambda x:(datetime.fromisoformat(x[1].replace('Z','+00:00')),x[0])):
  a=source(r,'forecasts.csv');b=source(r,'forecasts_r3.csv')
  if a is None or b is None:continue
  def group(rows):
   d={}
   for x in rows:
    k=tuple(x[y] for y in ['Date','Away','Home']);v=tuple(float(x[f]) for f in fields)
    if k in d and d[k]!=v:raise ValueError('Inconsistent per-market structural fields')
    d[k]=v
   return d
  aa,bb=group(a),group(b)
  for k in aa.keys()&bb.keys():
   observations+=1;selected.setdefault(k,(r,aa[k],bb[k]))
 if len(selected)!=28:raise ValueError('Unexpected cohort')
 out={'games':len(selected),'paired_capture_observations':observations,'dates':sorted({x[0] for x in selected}),'metrics':{}}
 for i,f in enumerate(fields):
  v=[b[i]-a[i] for r,a,b in selected.values()]
  out['metrics'][f]={'r3_minus_r4_mean':statistics.mean(v),'mean_absolute_difference':statistics.mean(abs(x) for x in v),'min':min(v),'max':max(v),'nonzero_games':sum(x!=0 for x in v)}
 out['home_win_direction_disagreements']=sum((a[0]>0)!=(b[0]>0) for r,a,b in selected.values());c.close();return out
