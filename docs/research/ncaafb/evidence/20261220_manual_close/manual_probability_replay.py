"""Pinned-definition replay of stored manual probabilities; no time/lineage admission."""
import ast,hashlib,json,math,tempfile,zipfile,argparse
from pathlib import Path
from collections import Counter
from probability_replay import ARCHIVE,SOURCE,SOURCE_SHA,SCORER,SCORER_SHA,SHADOW,OU,digest,require
from manual_export_audit import SHAS

def ev(win,push,odds):
 require(math.isfinite(odds) and abs(odds)>=100,'Invalid odds')
 return win*(odds/100 if odds>0 else 100/-odds)-(1-win-push)
def compare(r,v):
 require(all(math.isfinite(x) and 0<=x<=1 for x in v) and abs(sum(v)-1)<1e-10,'Invalid replay vector')
 errors={k:abs(float(r[k])-val) for k,val in [('win',v[0]),('push',v[1]),('ev',ev(v[0],v[1],float(r['odds'])))]}
 require(all(math.isfinite(x) and x<=1e-10 for x in errors.values()),'Stored probability/EV mismatch')
 return errors
def total_vector(r,p):
 require(r['market']=='Total' and r['side']=='Under' and float(r['pfpa'])-float(r['line'])<=-5,'Original total gate fails')
 require(not float(r['line']).is_integer(),'Integer total requires separate conditional treatment')
 return (p,0.,1-p)
def audit(archive,folder):
 p=Path(folder);require(digest(archive)==ARCHIVE,'Archive hash mismatch')
 for n,h in SHAS.items():require(digest(p/n)==h,'Manual original hash mismatch')
 j=json.loads((p/'NCAAFB_Betsheet_2026-12-19.json').read_text());require(j['release_sha256']==ARCHIVE,'Declared release differs')
 rs=j['rows'];supported=[r for r in rs if r['win'] is not None];missing=[r for r in rs if r['win'] is None]
 require((len(rs),len(supported),len(missing))==(400,81,319),'Stored population differs')
 require(all(r['push'] is None and r['ev'] is None for r in missing),'Missing rows partly populated')
 groups={}
 for r in supported:
  require(r['production'] is False and r['condition'] in ['Listed','If played'],'Unsupported source state')
  if r['model_version']==SHADOW:
   pair=groups.setdefault(r['game'],{});require(r['side'] not in pair,'Duplicate manual side');pair[r['side']]=r
 require(len(groups)==40,'Manual Shadow population differs')
 errors=[];model_counts=Counter();conditions=Counter();whole=0
 with zipfile.ZipFile(archive) as z,tempfile.TemporaryDirectory() as d:
  source=z.read(SOURCE);scorer=z.read(SCORER)
  require(hashlib.sha256(source).hexdigest()==SOURCE_SHA and hashlib.sha256(scorer).hexdigest()==SCORER_SHA,'Original definition differs')
  st=ast.parse(scorer.decode());assignments=[n for n in ast.walk(st) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='p' for t in n.targets) and ast.dump(n.value)==ast.dump(ast.parse('54/99',mode='eval').body)]
  require(len(assignments)==1 and "side!='Under' or pfpa-l>-5" in scorer.decode(),'Original totals definition differs')
  op=eval(compile(ast.Expression(assignments[0].value),'<pinned scalar>','eval'),{'__builtins__':{}})
  base='sports/ncaafb/recovered/20261126/';m=json.loads(z.read(base+'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json'))
  for n in ['NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json',m['source_params'],m['output_file'],m['source_historical_features']]:
   dest=Path(d)/base/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(base+n))
  node=next(n for n in ast.parse(source.decode()).body if isinstance(n,ast.ClassDef) and n.name=='FrozenShadow');env=dict(Path=Path,hashlib=hashlib,json=json,math=math)
  exec(compile(ast.Module(body=[node],type_ignores=[]),'<pinned Shadow>','exec'),env);model=env['FrozenShadow'](d)
  for game,pair in sorted(groups.items()):
   require(set(pair)=={'Away','Home'},'Incomplete manual pair');a,h=pair['Away'],pair['Home']
   require(a['condition']==h['condition'] and a['market']==h['market']=='Spread','Manual pair classification differs')
   require(float(a['line'])==-float(h['line']) and float(a['slope_diff'])==float(h['slope_diff']),'Paired manual inputs differ')
   line,ao,ho,slope=map(float,[a['line'],a['odds'],h['odds'],a['slope_diff']]);require(math.isfinite(slope),'Invalid raw slope')
   v=tuple(map(float,model.predict(line,ao,ho,slope)))
   for r,pred in [(a,v),(h,(v[2],v[1],v[0]))]:
    errors.append({'model':SHADOW,'condition':r['condition'],**compare(r,pred)});model_counts[SHADOW]+=1;conditions[r['condition']]+=1
   whole+=int(line.is_integer())
  for r in supported:
   if r['model_version']==SHADOW:continue
   require(r['model_version']==OU,'Unexpected populated model');v=total_vector(r,op)
   errors.append({'model':OU,'condition':r['condition'],**compare(r,v)});model_counts[OU]+=1;conditions[r['condition']]+=1
 return {'analysis':'N19-3i manual stored-probability/EV replay','input_sha256':SHAS,'archive_sha256':ARCHIVE,'definition_sha256':{SOURCE:SOURCE_SHA,SCORER:SCORER_SHA},
 'manual_rows':400,'replayed_rows':len(errors),'compared_win_push_ev_cells':len(errors)*3,'missing_probability_rows_preserved':len(missing),'shadow_matchup_labels':40,'shadow_whole_line_pairs':whole,
 'by_model':{k:{'rows':n,'max_probability_error':max(max(x['win'],x['push']) for x in errors if x['model']==k),'max_ev_error':max(x['ev'] for x in errors if x['model']==k)} for k,n in model_counts.items()},
 'condition_replayed_rows':dict(conditions),'shadow_condition_rows':dict(Counter(x['condition'] for x in errors if x['model']==SHADOW)),
 'totals_probability':op,'totals_pfpa':float(next(r for r in supported if r['model_version']==OU)['pfpa']),'totals_line':float(next(r for r in supported if r['model_version']==OU)['line']),
 'fixed_parameters':{'beta':model.beta,'sigma':model.sd,'key3':model.k3,'key7':model.k7},'quote_source':'Manual Bovada; observation time unverified',
 'explicit_feature_cutoff_utc':None,'explicit_quote_as_of_utc':None,'explicit_score_utc':None,'new_performance_games':0,'prospective_admissions':0,'probability_model_fits':0,
 'limitations':['Replay conditional on self-contained stored slopes/prices; feature derivation and observation times not independently authenticated.','10 If played Shadow vectors remain conditional matchup scenarios; no confirmed-game admission.','No loss-field backfill,missing-probability substitution,source-time copying,authority or sizing changes.','No outcomes or account/cash/parlay fields examined; no validation or realized P&L metric calculated.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive',required=True);p.add_argument('--folder',required=True);p.add_argument('--output',required=True);a=p.parse_args();r=audit(a.archive,a.folder)
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
