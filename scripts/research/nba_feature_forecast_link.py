"""Recompute saved structural forecasts from saved features and frozen JSON.

No refits, outcomes, network calls, account reads or writes.
"""
import csv,io,json,hashlib,sqlite3,math
from pathlib import Path

def identity(row):
 return hashlib.sha256(json.dumps(tuple(row[f] for f in ['Date','Away','Home']),separators=(',',':')).encode()).hexdigest()

def predict(row,model,logistic=False):
 z=model['intercept'];imputed=0
 for f in model['features']:
  field='f_'+f['Feature']
  if field not in row:raise ValueError('Missing feature column')
  raw=row[field]
  if raw.strip().lower() in ('','nan','none','null'):
   v=f['Imputer_Median'];imputed+=1
  else:v=float(raw)
  if not math.isfinite(v) or not f['Scaler_Scale']>0:raise ValueError('Invalid feature/scale')
  z+=(v-f['Scaler_Mean'])/f['Scaler_Scale']*f['Coefficient_Standardized']
 if logistic:z=1/(1+math.exp(-z)) if z>=0 else math.exp(z)/(1+math.exp(z))
 return z,imputed

def audit(database,manifest,coefficients):
 p=Path(database)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=manifest['database_sha256']:raise ValueError('Database hash mismatch')
 c=sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True);cache={};checks=[];pins=set();imputed=0
 def read(run,name,expected):
  if name not in ['forecasts.csv','forecasts_r3.csv','features_r3.csv','features_r4.csv']:raise ValueError('Disallowed source')
  k=(run,name)
  if k not in cache:
   h=c.execute('select source_sha256 from md_run_inputs where run_id=? and stage_path=?',(run,name)).fetchone()[0]
   b=b''.join(x[0] for x in c.execute('select data from md_source_file_chunks where sha256=? order by chunk_no',(h,)))
   if h!=expected or hashlib.sha256(b).hexdigest()!=h:raise ValueError('Source pin mismatch')
   cache[k]=list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))));pins.add(h)
  return cache[k]
 for candidate in manifest['candidates']:
  cid=candidate['candidate_sha256'];run=candidate['run_id']
  for label,forecast_name in [('r3','forecasts_r3.csv'),('r4','forecasts.csv')]:
   f=read(run,'features_'+label+'.csv',candidate['features'][label]['source_sha256']);fr=[x for x in f if identity(x)==cid]
   if len(fr)!=1:raise ValueError('Feature identity mismatch')
   fc=read(run,forecast_name,candidate['source_sha256'][label+'_forecasts']);rr=[x for x in fc if identity(x)==cid]
   if not rr:raise ValueError('Missing forecasts')
   for model,field,logistic,tolerance in [('spread_structural','Model_Home_Margin',False,1e-9),('total_structural','Predicted_Total',False,1e-9),('moneyline_structural','Structural_Home_Win_P',True,1e-12)]:
    pred,n=predict(fr[0],coefficients['models'][model],logistic);imputed+=n
    values={float(x[field]) for x in rr}
    if len(values)!=1:raise ValueError('Inconsistent market-row forecast')
    delta=abs(pred-next(iter(values)));checks.append((label,field,delta,delta<=tolerance))
 c.close()
 if len(manifest['candidates'])!=28 or len(checks)!=168:raise ValueError('Unexpected coverage')
 groups=[]
 for label in ['r3','r4']:
  for field in ['Model_Home_Margin','Predicted_Total','Structural_Home_Win_P']:
   v=[x for x in checks if x[:2]==(label,field)];groups.append(dict(model=label,forecast=field,n=len(v),passed=sum(x[3] for x in v),max_absolute_difference=max(x[2] for x in v)))
 return dict(candidate_games=28,model_game_pairs=56,comparisons=len(checks),passed=sum(x[3] for x in checks),verified_unique_source_pins=len(pins),imputed_feature_uses=imputed,groups=groups,validation_class='SAVED_FEATURE_TO_FORECAST_CONSISTENCY',independent_feature_availability_certified=False)
