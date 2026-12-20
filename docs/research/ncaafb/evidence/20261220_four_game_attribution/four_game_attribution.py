"""All-subset deterministic attribution of source additions; no outcomes or refit."""
import ast,hashlib,json,math,tempfile,zipfile,argparse,itertools
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
import pandas as pd
from probability_replay import ARCHIVE,SOURCE,SOURCE_SHA,SHADOW,digest,require,rows,compare
from feature_probability_sensitivity import OLD_SHA,NEW_SHA,LEDGER_SHA
ADDED=['401860926','401860927','401860928','401860929']
LABELS=['Boise State at Colorado State','Oregon State at Fresno State','Texas State at Utah State','San Diego State at Washington State']
FEATURE='src/sports_platform/models/cfb_features.py'
FEATURE_SHA='855ca8bb81c1d119b26d59bfda02564b6d2226ecbd09db22ace5abe4955a5ab4'
CONTRACT='src/sports_platform/contracts.py'
CONTRACT_SHA='0d3a4efaa53d204713e588830dec704aeccbd327d9c6234c5f22bf8a3d330565'
def shapley(values):
 v=np.asarray(values,dtype=float);require(len(v)==16 and np.isfinite(v).all(),'Expected16 finite subset values')
 result=[]
 for i in range(4):
  terms=[]
  for mask in range(16):
   if mask&(1<<i):continue
   k=mask.bit_count();weight=math.factorial(k)*math.factorial(3-k)/math.factorial(4)
   terms.append(weight*(v[mask|(1<<i)]-v[mask]))
  result.append(np.sum(terms,axis=0))
 return np.array(result)
def extract(z,name,sha,node_name,env):
 b=z.read(name);require(hashlib.sha256(b).hexdigest()==sha,'Original source differs')
 node=next(n for n in ast.parse(b.decode()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==node_name)
 exec(compile(ast.Module(body=[node],type_ignores=[]),'<checksum-pinned '+node_name+'>','exec'),env)
 return env[node_name]
def feature_error(expected,actual):
 a=expected.set_index('game_id').sort_index();b=actual.set_index('game_id').sort_index();require(list(a.index.astype(str))==list(b.index.astype(str)),'Endpoint ID mismatch')
 require(a[['week','a','h']].equals(b[['week','a','h']]),'Endpoint identity mismatch')
 e=float(np.max(np.abs(a[['slope_diff','pfpa','z']].to_numpy(float)-b[['slope_diff','pfpa','z']].to_numpy(float))))
 require(math.isfinite(e) and e<1e-10,'Feature endpoint mismatch');return e
def audit(archive,originals):
 p=Path(originals)
 hashes={'dec15_features.csv':OLD_SHA,'features.csv':NEW_SHA,'all.csv':LEDGER_SHA,'model_input.csv':'df354741739a4d114e28494d97562b7bc97f164cf77d04d319d05c3b4ddfd681','run_receipt.json':'4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2'}
 require(digest(archive)==ARCHIVE,'Archive hash mismatch')
 for n,h in hashes.items():require(digest(p/n)==h,'Input hash mismatch: '+n)
 receipt=json.loads((p/'run_receipt.json').read_text());schedule=pd.read_csv(p/'model_input.csv',dtype={'game_id':str})
 require(len(schedule)==823 and len(set(schedule.game_id))==823,'Input population differs')
 additions=schedule[schedule.game_id.isin(ADDED)];require(len(additions)==4 and additions.week.eq(13).all(),'Four prior IDs differ')
 ledger=rows(p/'all.csv');pairs={}
 for r in ledger:
  if r['model_version']==SHADOW and r['p_win']:
   pair=pairs.setdefault(r['event_id'],{});require(r['side'] not in pair,'Duplicate supported side');pair[r['side']]=r
 gids=sorted(pairs);require(len(gids)==34 and all(set(x)=={'Away','Home'} for x in pairs.values()),'Supported population differs')
 values=[];slopes=[];counts=[];endpoint_errors={};replay_error=0.
 with zipfile.ZipFile(archive) as z,tempfile.TemporaryDirectory() as d:
  env=dict(Path=Path,np=np,pd=pd,hashlib=hashlib,datetime=datetime,timezone=timezone,json=json,math=math)
  extract(z,CONTRACT,CONTRACT_SHA,'utc',env);compute=extract(z,FEATURE,FEATURE_SHA,'compute',env)
  cls=extract(z,SOURCE,SOURCE_SHA,'FrozenShadow',env);base='sports/ncaafb/recovered/20261126/'
  manifest=json.loads(z.read(base+'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json'))
  for n in ['NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json',manifest['source_params'],manifest['output_file'],manifest['source_historical_features']]:
   dest=Path(d)/base/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(base+n))
  model=cls(d)
  for mask in range(16):
   removed=[ADDED[i] for i in range(4) if not mask&(1<<i)]
   subset=schedule[~schedule.game_id.isin(removed)];path=Path(d)/('subset_'+str(mask)+'.csv');subset.to_csv(path,index=False)
   f,fr=compute(path,16,receipt['feature_cutoff'],receipt['observed'],retrospective=True);target=f[f.week.eq(16)].copy();target.game_id=target.game_id.astype(str)
   if mask in [0,15]:endpoint_errors[str(mask)]=feature_error(pd.read_csv(p/('dec15_features.csv' if mask==0 else 'features.csv'),dtype={'game_id':str}),target)
   idx=target.set_index('game_id');vector=[];ss=[]
   for gid in gids:
    pair=pairs[gid];a,h=pair['Away'],pair['Home'];require(float(a['line'])==-float(h['line']),'Paired quote mismatch')
    s=float(idx.loc[gid,'slope_diff']);v=tuple(map(float,model.predict(float(a['line']),float(a['odds']),float(h['odds']),s)))
    require(all(math.isfinite(x) and 0<=x<=1 for x in v) and abs(sum(v)-1)<1e-10,'Subset vector invalid')
    vector.append(v);ss.append(s)
    if mask==15:replay_error=max(replay_error,compare(a,v),compare(h,(v[2],v[1],v[0])))
   values.append(vector);slopes.append(ss);counts.append({'mask':mask,'included':[ADDED[i] for i in range(4) if mask&(1<<i)],'schedule_rows':len(subset),'feature_rows':fr['rows']})
 v=np.array(values);phi=shapley(v);sphi=shapley(slopes);delta=v[15]-v[0];efficiency=float(np.max(np.abs(phi.sum(axis=0)-delta)))
 require(efficiency<1e-12,'Shapley efficiency fails')
 singleton=sum((v[1<<i]-v[0] for i in range(4)));interaction=delta-singleton
 games=[]
 for j,gid in enumerate(gids):
  games.append({'event_id':gid,'matchup':pairs[gid]['Away']['matchup'],'total_away_change_pp':float(100*delta[j,0]),'joint_minus_sum_singletons_pp':float(100*interaction[j,0]),'contributions':[{'added_id':ADDED[i],'label':LABELS[i],'away_win_shapley_pp':float(100*phi[i,j,0]),'push_shapley_pp':float(100*phi[i,j,1]),'home_win_shapley_pp':float(100*phi[i,j,2]),'raw_slope_shapley':float(sphi[i,j])} for i in range(4)]})
 return {'analysis':'N19-3f sixteen-subset source attribution','input_sha256':hashes,'archive_sha256':ARCHIVE,'source_sha256':{FEATURE:FEATURE_SHA,CONTRACT:CONTRACT_SHA,SOURCE:SOURCE_SHA},
 'model_id':SHADOW,'subset_counts':counts,'physical_games':34,'supported_sides':68,'counterfactual_game_vectors':16*34,'feature_endpoint_max_errors':endpoint_errors,'current_saved_max_error':replay_error,
 'max_shapley_efficiency_error':efficiency,'max_slope_efficiency_error':float(np.max(np.abs(sphi.sum(axis=0)-(np.array(slopes)[15]-np.array(slopes)[0])))),
 'overall_mean_absolute_change_pp':float(np.mean(abs(100*delta[:,0]))),'overall_max_absolute_change_pp':float(np.max(abs(100*delta[:,0]))),
 'max_joint_minus_sum_singletons_pp':float(np.max(abs(100*interaction[:,0]))),'mean_abs_joint_minus_sum_singletons_pp':float(np.mean(abs(100*interaction[:,0]))),
 'source_summary':[{'added_id':ADDED[i],'label':LABELS[i],'mean_signed_shapley_pp':float(np.mean(100*phi[i,:,0])),'mean_absolute_shapley_pp':float(np.mean(abs(100*phi[i,:,0]))),'max_absolute_shapley_pp':float(np.max(abs(100*phi[i,:,0])))} for i in range(4)],
 'games':games,'subset_game_values':v.tolist(),'fixed_parameters':{'beta':model.beta,'sigma':model.sd,'key3':model.k3,'key7':model.k7},
 'feature_cutoff':receipt['feature_cutoff'],'source_observed':receipt['observed'],'quote_as_of':receipt['first_quote_utc'],'score_utc':receipt['score_utc'],
 'probability_model_fits':0,'new_performance_games':0,'prospective_admissions':0,'missing_probability_rows_preserved':321,
 'limitations':['Deterministic source-inclusion attribution, not causal outcome inference or a new forecast.','All16 subsets reuse34 games;544 vectors are not544 independent validation games.','No new training, calibration, live quotes, outcomes, wagers or operational changes.','Historical feature/training chronology and postseason extrapolation remain unresolved.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive',required=True);p.add_argument('--originals',required=True);p.add_argument('--output',required=True);a=p.parse_args();r=audit(a.archive,a.originals)
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
