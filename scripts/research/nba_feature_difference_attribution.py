"""Exact linear/logit feature-gap attribution. No outcome or account access."""
import json,csv,io,hashlib,sqlite3,statistics,math
from pathlib import Path

def identity(r):return hashlib.sha256(json.dumps(tuple(r[k] for k in ['Date','Away','Home']),separators=(',',':')).encode()).hexdigest()
def contributions(a,b,model):
 return {f['Feature']:(float(a['f_'+f['Feature']])-float(b['f_'+f['Feature']]))/f['Scaler_Scale']*f['Coefficient_Standardized'] for f in model['features']}
def logit(p):return math.log(p/(1-p))
def audit(database,manifest,coeff):
 path=Path(database)
 if hashlib.sha256(path.read_bytes()).hexdigest()!=manifest['database_sha256']:raise ValueError('Database hash mismatch')
 c=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True);cache={};pins=set();values={'spread_structural':[],'moneyline_structural':[]};residuals={'spread_structural':[],'moneyline_structural':[]};rawdiff={};change_counts={}
 def read(run,name,expected):
  if name not in ['features_r3.csv','features_r4.csv','forecasts.csv','forecasts_r3.csv']:raise ValueError('Disallowed source')
  k=run,name
  if k not in cache:
   sha=c.execute('select source_sha256 from md_run_inputs where run_id=? and stage_path=?',(run,name)).fetchone()[0];b=b''.join(x[0] for x in c.execute('select data from md_source_file_chunks where sha256=? order by chunk_no',(sha,)))
   if sha!=expected or hashlib.sha256(b).hexdigest()!=sha:raise ValueError('Pin mismatch')
   cache[k]=list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))));pins.add(sha)
  return cache[k]
 for item in manifest['candidates']:
  cid=item['candidate_sha256'];run=item['run_id'];features={};predictions={}
  for model,fn in [('r3','forecasts_r3.csv'),('r4','forecasts.csv')]:
   fr=[r for r in read(run,'features_'+model+'.csv',item['features'][model]['source_sha256']) if identity(r)==cid]
   if len(fr)!=1:raise ValueError('Feature match failure')
   features[model]=fr[0];rr=[r for r in read(run,fn,item['source_sha256'][model+'_forecasts']) if identity(r)==cid]
   if not rr:raise ValueError('Forecast match failure')
   predictions[model]=rr[0]
  for model,field in [('spread_structural','Model_Home_Margin'),('moneyline_structural','Structural_Home_Win_P')]:
   delta=contributions(features['r3'],features['r4'],coeff['models'][model]);values[model].append(delta)
   p3=float(predictions['r3'][field]);p4=float(predictions['r4'][field]);target=p3-p4 if model=='spread_structural' else logit(p3)-logit(p4)
   error=abs(sum(delta.values())-target);residuals[model].append(error)
   if error>1e-10:raise ValueError('Attribution reconstruction mismatch')
  for f in coeff['models']['spread_structural']['features']:
   name=f['Feature'];d=float(features['r3']['f_'+name])-float(features['r4']['f_'+name]);rawdiff.setdefault(name,[]).append(d)
 c.close();out={}
 for model,rows in values.items():
  out[model]={'mean_total_gap':statistics.mean(sum(v.values()) for v in rows),'max_reconstruction_residual':max(residuals[model]),'features':{name:{'changed_games':sum(x!=0 for x in rawdiff[name]),'mean_raw_feature_difference':statistics.mean(rawdiff[name]),'mean_contribution':statistics.mean(v[name] for v in rows),'mean_absolute_contribution':statistics.mean(abs(v[name]) for v in rows)} for name in rows[0]}}
 if len(manifest['candidates'])!=28:raise ValueError('Cohort mismatch')
 return dict(games=28,verified_unique_source_pins=len(pins),convention='R3 minus R4; margin points and ML logit units',models=out,interpretation='algebraic prediction attribution, not causal loss or cash attribution')
