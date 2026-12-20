"""Replay only saved supported Dec19 vectors from pinned original definitions."""
import ast,csv,hashlib,json,math,tempfile,zipfile
from pathlib import Path
from collections import Counter
ARCHIVE='01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247'
SHADOW='NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119'
OU='EXISTING-OU-RESEARCH-UNCHANGED'
SOURCE='src/sports_platform/models/ncaafb_shadow.py'
SOURCE_SHA='564dcc972cf9ee0f5d1fcc8e004bf0d269cb1e9a7859e19c4df12788598ca0fe'
SCORER='tools/score_all.py'
SCORER_SHA='c9ad7ae5dd8c2aec4b9b7b377bfdfc0cf6695e4e6e6273caa8714d2ee9fa4547'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(ok,msg):
 if not ok:raise ValueError(msg)
def rows(p):
 with Path(p).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def compare(saved,predicted,tol=1e-10):
 require(all(math.isfinite(float(x)) and 0<=float(x)<=1 for x in predicted),'Invalid replay vector')
 require(abs(sum(predicted)-1)<1e-10,'Replay vector sum')
 errors=[abs(float(saved[k])-v) for k,v in zip(['p_win','p_push','p_loss'],predicted)]
 require(all(math.isfinite(x) and x<=tol for x in errors),'Stored probability mismatch')
 return max(errors)
def ou_vector(r,f,p):
 require(r['market']=='Total' and r['side']=='Under' and float(f['pfpa'])-float(r['line'])<=-5,'Original OU gate fails')
 require(not float(r['line']).is_integer(),'Conditional total unsupported by this replay')
 return (p,0.,1-p)
def audit(archive,originals):
 p=Path(originals);require(digest(archive)==ARCHIVE,'Archive hash mismatch')
 require(digest(p/'run_receipt.json')=='4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2','Receipt hash mismatch')
 receipt=json.loads((p/'run_receipt.json').read_text())
 for n in ['features.csv','all.csv']:require(digest(p/n)==receipt['files'][n],'Input hash mismatch: '+n)
 fs=rows(p/'features.csv');require(len({x['game_id'] for x in fs})==len(fs),'Duplicate feature IDs');features={x['game_id']:x for x in fs}
 ledger=rows(p/'all.csv');supported=[x for x in ledger if x['p_win']];missing=[x for x in ledger if not x['p_win']]
 require(len(ledger)==390 and len(supported)==69,'Saved population changed')
 require(all(not x['p_push'] and not x['p_loss'] for x in missing),'Missing probability partly populated')
 with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory() as d:
  source=z.read(SOURCE);scorer=z.read(SCORER)
  require(hashlib.sha256(source).hexdigest()==SOURCE_SHA,'Shadow source hash mismatch')
  require(hashlib.sha256(scorer).hexdigest()==SCORER_SHA,'Totals source hash mismatch')
  # Source-pinned gate and scalar from original scorer; no module entry point.
  st=ast.parse(scorer.decode());assignments=[n for n in ast.walk(st) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='p' for t in n.targets) and ast.dump(n.value)==ast.dump(ast.parse('54/99',mode='eval').body)]
  require(len(assignments)==1,'Original OU scalar definition differs')
  original_ou=eval(compile(ast.Expression(assignments[0].value),'<pinned OU scalar>','eval'),{'__builtins__':{}})
  require("side!='Under' or pfpa-l>-5" in scorer.decode(),'Original OU gate differs')
  base='sports/ncaafb/recovered/20261126/'
  manifest=json.loads(z.read(base+'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json'))
  for name in ['NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json',manifest['source_params'],manifest['output_file'],manifest['source_historical_features']]:
   dest=Path(d)/base/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(base+name))
  node=next(n for n in ast.parse(source.decode()).body if isinstance(n,ast.ClassDef) and n.name=='FrozenShadow')
  env={'Path':Path,'hashlib':hashlib,'json':json,'math':math}
  exec(compile(ast.Module(body=[node],type_ignores=[]),'<checksum-pinned FrozenShadow>','exec'),env)
  model=env['FrozenShadow'](d) # Original manifest validates its three dependency hashes.
  pairs={};out=[];seen=set()
  for r in supported:
   require(r['numeric_score_status']=='SCORED_EV' and r['matchup_status']=='CONFIRMED','Supported row state differs')
   require(r['event_id'] in features,'Missing target feature')
   key=(r['event_id'],r['model_version'],r['side']);require(key not in seen,'Duplicate supported row');seen.add(key)
   f=features[r['event_id']]
   if r['model_version']==SHADOW:
    if r['event_id'] not in pairs:
     ss=[x for x in supported if x['event_id']==r['event_id'] and x['model_version']==SHADOW]
     require(len(ss)==2 and {x['side'] for x in ss}=={'Away','Home'},'Incomplete Shadow pair')
     away=next(x for x in ss if x['side']=='Away');home=next(x for x in ss if x['side']=='Home')
     require(float(away['line'])==-float(home['line']),'Paired spread mismatch')
     pairs[r['event_id']]=model.predict(float(away['line']),float(away['odds']),float(home['odds']),float(f['slope_diff']))
    a,pu,h=pairs[r['event_id']];prediction=(a,pu,h) if r['side']=='Away' else (h,pu,a)
   elif r['model_version']==OU:
    prediction=ou_vector(r,f,original_ou)
   else:raise ValueError('Unexpected supported release')
   prediction=tuple(map(float,prediction))
   error=compare(r,prediction)
   out.append({'model':r['model_version'],'side':r['side'],'error':error,'push':prediction[1],'p':prediction[0],'whole_line':float(r['line']).is_integer()})
  params={'beta':model.beta,'sigma':model.sd,'key_3_multiplier':model.k3,'key_7_multiplier':model.k7}
 return {'analysis':'N19-3d Dec19 supported-vector replay','run':'20261219T130003Z_c48912d6','archive_sha256':ARCHIVE,'source_sha256':{SOURCE:SOURCE_SHA,SCORER:SCORER_SHA},
 'original_input_sha256':{n:digest(p/n) for n in ['run_receipt.json','features.csv','all.csv']},'target_feature_rows':len(fs),'ledger_rows':len(ledger),'replayed_vectors':len(out),'numeric_probability_cells':len(out)*3,'untouched_missing_rows':len(missing),'physical_games':len(pairs),
 'by_model':{m:{'vectors':sum(x['model']==m for x in out),'max_absolute_error':max(x['error'] for x in out if x['model']==m),'min_p_win':min(x['p'] for x in out if x['model']==m),'max_p_win':max(x['p'] for x in out if x['model']==m)} for m in {x['model'] for x in out}},
 'shadow_whole_line_vectors':sum(x['model']==SHADOW and x['whole_line'] for x in out),'shadow_positive_push_vectors':sum(x['model']==SHADOW and x['push']>0 for x in out),
 'frozen_parameters':params,'dependency_sha256':{k:manifest[k] for k in ['source_params_sha256','output_sha256','source_historical_features_sha256']},'ou_probability':original_ou,
 'feature_cutoff':receipt['feature_cutoff'],'source_observed':receipt['observed'],'quote_as_of':receipt['first_quote_utc'],'score_utc':receipt['score_utc'],
 'probability_model_fits':0,'new_performance_games':0,'prospective_admissions':0,'limitations':['Supported saved vectors only; no missing probability filled.','Original source dependency hashes do not establish independent historical training/cutoff chronology.','Postseason extrapolation and retrospective feature receipt persist; no outcomes joined or performance metrics computed.','Scalar OU rule is legacy empirical54/99, not a new probability calibration.']}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--archive',required=True);p.add_argument('--originals',required=True);p.add_argument('--output',required=True);a=p.parse_args();result=audit(a.archive,a.originals)
 with open(a.output,'x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
