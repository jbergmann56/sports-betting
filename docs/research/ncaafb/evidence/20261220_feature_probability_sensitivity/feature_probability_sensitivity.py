"""Fixed-quote retrospective feature sensitivity, restricted to saved Shadow support."""
import argparse,ast,hashlib,json,math,tempfile,zipfile,statistics
from pathlib import Path
from probability_replay import ARCHIVE,SOURCE,SOURCE_SHA,SHADOW,digest,require,rows,compare
OLD_SHA='ad36c3bb248a68737550b2a353af2669ef07d3019ba6136215690edfa704416d'
NEW_SHA='3a3ba4c4aab61432daaea72a0654e22962fb987577cff3c1b4b9dfd7133a4849'
LEDGER_SHA='e0af286c31794ace55669742bb07c80b5b89caa06ed0bb68281f6d7d4342ec8d'
def indexed(features):
 out={x['game_id']:x for x in features};require(len(out)==len(features),'Duplicate feature IDs');return out
def changes(old,new):
 require(len(old)==len(new)==3,'Wrong vector size')
 for v in (old,new):require(all(math.isfinite(float(x)) and 0<=float(x)<=1 for x in v) and abs(sum(v)-1)<1e-10,'Invalid probability vector')
 delta=[float(b-a) for a,b in zip(old,new)]
 return delta,float(sum(abs(x) for x in delta)/2)
def summarize(rs):
 require(bool(rs),'Empty comparison population')
 a=[abs(r['delta_away_win_pp']) for r in rs]
 return {'games':len(rs),'mean_signed_away_win_change_pp':statistics.mean(r['delta_away_win_pp'] for r in rs),
 'mean_absolute_away_win_change_pp':statistics.mean(a),'median_absolute_away_win_change_pp':statistics.median(a),
 'max_absolute_away_win_change_pp':max(a),'max_absolute_push_change_pp':max(abs(r['delta_push_pp']) for r in rs),
 'mean_total_variation_pp':statistics.mean(r['total_variation_pp'] for r in rs),
 'max_total_variation_pp':max(r['total_variation_pp'] for r in rs),
 'abs_away_win_over_0_1pp':sum(x>.1 for x in a),'abs_away_win_over_0_5pp':sum(x>.5 for x in a),'abs_away_win_over_1pp':sum(x>1 for x in a)}
def audit(archive,originals):
 p=Path(originals)
 for path,h in [(archive,ARCHIVE),(p/'dec15_features.csv',OLD_SHA),(p/'features.csv',NEW_SHA),(p/'all.csv',LEDGER_SHA)]:require(digest(path)==h,'Source hash mismatch: '+str(path))
 old,new=indexed(rows(p/'dec15_features.csv')),indexed(rows(p/'features.csv'))
 require(set(old)==set(new) and len(old)==48,'Feature populations differ')
 for gid in old:require(tuple(old[gid][k] for k in ['week','a','h'])==tuple(new[gid][k] for k in ['week','a','h']),'Feature identity differs')
 ledger=rows(p/'all.csv');supported=[r for r in ledger if r['model_version']==SHADOW and r['p_win']]
 require(len(supported)==68,'Saved Shadow support changed');require(sum(not r['p_win'] for r in ledger)==321,'Missing population changed')
 pairs={}
 for r in supported:
  require(r['numeric_score_status']=='SCORED_EV' and r['matchup_status']=='CONFIRMED','Saved row state differs')
  pair=pairs.setdefault(r['event_id'],{});require(r['side'] not in pair,'Duplicate supported side');pair[r['side']]=r
 require(len(pairs)==34,'Saved physical population differs')
 with zipfile.ZipFile(archive) as z,tempfile.TemporaryDirectory() as d:
  source=z.read(SOURCE);require(hashlib.sha256(source).hexdigest()==SOURCE_SHA,'Frozen source differs')
  base='sports/ncaafb/recovered/20261126/'
  manifest=json.loads(z.read(base+'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json'))
  for name in ['NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json',manifest['source_params'],manifest['output_file'],manifest['source_historical_features']]:
   dest=Path(d)/base/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(base+name))
  node=next(n for n in ast.parse(source.decode()).body if isinstance(n,ast.ClassDef) and n.name=='FrozenShadow');env=dict(Path=Path,hashlib=hashlib,json=json,math=math)
  exec(compile(ast.Module(body=[node],type_ignores=[]),'<pinned FrozenShadow>','exec'),env);model=env['FrozenShadow'](d)
  result=[];max_replay_error=0.
  for gid,pair in sorted(pairs.items()):
   require(set(pair)=={'Away','Home'} and gid in old,'Missing pair or old feature');a,h=pair['Away'],pair['Home']
   require(float(a['line'])==-float(h['line']),'Paired line differs')
   line,ao,ho=map(float,[a['line'],a['odds'],h['odds']]);s0,s1=float(old[gid]['slope_diff']),float(new[gid]['slope_diff'])
   require(math.isfinite(s0) and math.isfinite(s1),'Nonfinite slope')
   v0=tuple(map(float,model.predict(line,ao,ho,s0)));v1=tuple(map(float,model.predict(line,ao,ho,s1)))
   max_replay_error=max(max_replay_error,compare(a,v1),compare(h,(v1[2],v1[1],v1[0])))
   delta,tv=changes(v0,v1)
   result.append({'event_id':gid,'matchup':a['matchup'],'away_line':line,'away_odds':ao,'home_odds':ho,'line_type':'WHOLE' if line.is_integer() else 'HALF',
    'old_slope':s0,'new_slope':s1,'slope_change':s1-s0,'old_away_p_win':v0[0],'new_away_p_win':v1[0],
    'delta_away_win_pp':100*delta[0],'delta_push_pp':100*delta[1],'delta_home_win_pp':100*delta[2],'total_variation_pp':100*tv})
 return {'analysis':'N19-3e fixed-Dec19-quote sensitivity to Dec15/Dec19 slope inputs','originals_sha256':{'dec15_features.csv':OLD_SHA,'features.csv':NEW_SHA,'all.csv':LEDGER_SHA},'archive_sha256':ARCHIVE,'shadow_source_sha256':SOURCE_SHA,
 'model_id':SHADOW,'fixed_parameters':{'beta':model.beta,'sigma':model.sd,'key3':model.k3,'key7':model.k7},
 'baseline':'Counterfactual Dec15 raw slopes at fixed original Dec19 quotes','comparison':'Dec19 raw slopes at those identical quotes; saved outputs unchanged',
 'overall':summarize(result),'by_line_type':{k:summarize([r for r in result if r['line_type']==k]) for k in ['WHOLE','HALF']},
 'away_win_increases':sum(r['delta_away_win_pp']>1e-10 for r in result),'away_win_decreases':sum(r['delta_away_win_pp']< -1e-10 for r in result),
 'max_current_saved_replay_error':max_replay_error,'max_vector_delta_sum_error':max(abs(r['delta_away_win_pp']+r['delta_push_pp']+r['delta_home_win_pp'])/100 for r in result),
 'rows':result,'missing_probability_rows_preserved':321,'existing_ou_rows_not_analyzed':1,'new_performance_games':0,'prospective_admissions':0,'probability_model_fits':0,
 'limitations':['Counterfactual retrospective source sensitivity, not a Dec15 forecast at quotes possessed then.','Four-added-game input explanation comes from prior fixed-code deletion audit; source chronology is not independently authenticated.','No outcomes, recalibration, gate expansion, EV/Kelly/tier or operational forecast changes.','Fixed-population deterministic changes; no inferential confidence intervals or performance metrics estimated.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive',required=True);p.add_argument('--originals',required=True);p.add_argument('--output',required=True);a=p.parse_args();r=audit(a.archive,a.originals)
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
