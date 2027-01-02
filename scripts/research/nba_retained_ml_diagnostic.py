"""Descriptive moneyline diagnostics. No calibration fit or parameter selection."""
import math,statistics

def auc(pairs):
 pos=[p for p,y in pairs if y==1];neg=[p for p,y in pairs if y==0]
 if not pos or not neg:return None
 return sum((a>b)+.5*(a==b) for a in pos for b in neg)/(len(pos)*len(neg))

def bin_index(p):
 return min(4,int(p*5))

def diagnose(pairs):
 if not pairs:return {'n':0,'auc':None,'bins':[]}
 if not all(math.isfinite(p) and 0<p<1 and y in (0,1) for p,y in pairs):raise ValueError('Invalid probability or outcome')
 bins=[]
 for i in range(5):
  v=[(p,y) for p,y in pairs if bin_index(p)==i]
  mp=statistics.mean(p for p,y in v) if v else None;oy=statistics.mean(y for p,y in v) if v else None
  bins.append(dict(lower=i/5,upper=(i+1)/5,n=len(v),mean_probability=mp,home_win_fraction=oy,gap=mp-oy if v else None))
 return dict(n=len(pairs),home_wins=sum(y for p,y in pairs),mean_home_probability=statistics.mean(p for p,y in pairs),home_win_fraction=statistics.mean(y for p,y in pairs),winner_accuracy=statistics.mean(int((p>.5)==bool(y)) for p,y in pairs),mean_winner_confidence=statistics.mean(max(p,1-p) for p,y in pairs),minimum_probability=min(p for p,y in pairs),maximum_probability=max(p for p,y in pairs),auc=auc(pairs),bins=bins)

"""Read-only retained NBA accuracy diagnostic. No account data, fitting or writes."""
import csv,io,json,hashlib,sqlite3,math,statistics,collections
from pathlib import Path
from datetime import datetime
FIELDS=('Model_Home_Margin','Predicted_Total','Structural_Home_Win_P')
def losses(pred,away,home):
 m,t,p=pred
 if not all(math.isfinite(x) for x in pred) or not 0<p<1:raise ValueError('Invalid forecast')
 e=m-(home-away);et=t-(home+away);y=int(home>away)
 return dict(margin_mae=abs(e),margin_mse=e*e,margin_bias=e,total_mae=abs(et),total_mse=et*et,total_bias=et,brier=(p-y)**2,logloss=-math.log(p if y else 1-p))
def run(database):
 path=Path(database);digest=hashlib.sha256(path.read_bytes()).hexdigest()
 if digest!='15c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d':raise ValueError('Database hash mismatch')
 c=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True);pins=set()
 def rows(r,n):
  h=c.execute('select source_sha256 from md_run_inputs where run_id=? and stage_path=?',(r,n)).fetchone()
  if h is None:return None
  b=b''.join(x[0] for x in c.execute('select data from md_source_file_chunks where sha256=? order by chunk_no',(h[0],)))
  if hashlib.sha256(b).hexdigest()!=h[0]:raise ValueError('Pin mismatch')
  pins.add(h[0]);d={}
  for x in csv.DictReader(io.StringIO(b.decode('utf-8-sig'))):
   k=tuple(x[y] for y in ('Date','Away','Home'));v=tuple(float(x[f]) for f in FIELDS)
   if k in d and d[k]!=v:raise ValueError('Inconsistent structural fields')
   d[k]=v
  return d
 selected={};observations=0
 rr=c.execute("select run_id,input_cutoff_utc from md_model_runs where sport='NBA'").fetchall()
 for r,t in sorted(rr,key=lambda x:(datetime.fromisoformat(x[1].replace('Z','+00:00')),x[0])):
  a,b=rows(r,'forecasts.csv'),rows(r,'forecasts_r3.csv')
  if a is None or b is None:continue
  for k in a.keys()&b.keys():observations+=1;selected.setdefault(k,(r,a[k],b[k]))
 if len(selected)!=28 or observations!=59:raise ValueError('Cohort mismatch')
 values={'R3':[],'R4':[]};excluded=collections.Counter();bydate=collections.Counter();wins=ties=loss=0
 observed=[];source=collections.Counter();ml_pairs={'R3':[],'R4':[]}
 for k,(r,a,b) in sorted(selected.items()):
  zz=c.execute("select away_score,home_score,status,espn_game_id,observed_utc,source_file from official_game_results where sport='NBA' and game_date=? and away_team=? and home_team=?",k).fetchall()
  if len(zz)!=1:excluded['missing_or_ambiguous']+=1;continue
  away,home,status,eid,obs,src=zz[0]
  if str(status).upper()!='FINAL' or not eid or not obs or away is None or home is None or min(away,home)<0 or int(away)!=away or int(home)!=home or away==home:
   excluded['invalid_or_nonfinal']+=1;continue
  l4,l3=losses(a,away,home),losses(b,away,home);ml_pairs['R4'].append((a[2],int(home>away)));ml_pairs['R3'].append((b[2],int(home>away)));values['R4'].append(l4);values['R3'].append(l3);bydate[k[0]]+=1;observed.append(obs);source[src.split(':')[0]]+=1
  wins+=l3['margin_mae']<l4['margin_mae'];ties+=l3['margin_mae']==l4['margin_mae'];loss+=l3['margin_mae']>l4['margin_mae']
 c.close();result={'database_sha256':digest,'unique_verified_forecast_pins':len(pins),'candidate_games':28,'paired_observations':59,'included_games':len(values['R3']),'excluded':dict(excluded),'by_date':dict(bydate),'outcome_observed_min':min(observed) if observed else None,'outcome_observed_max':max(observed) if observed else None,'outcome_sources':dict(source),'metrics':{},'r3_margin_error_wins_ties_losses':[wins,ties,loss],'validation_class':'retained_retrospective_uncertified_oos'}
 if not values['R3']:return result
 for model,v in values.items():
  ag={k:statistics.mean(x[k] for x in v) for k in v[0]}
  ag['margin_rmse']=math.sqrt(ag.pop('margin_mse'));ag['total_rmse']=math.sqrt(ag.pop('total_mse'));result['metrics'][model]=ag
 result['r3_minus_r4']={k:result['metrics']['R3'][k]-result['metrics']['R4'][k] for k in result['metrics']['R3']}
 result['moneyline_diagnostics']={m:diagnose(v) for m,v in ml_pairs.items()}
 return result
