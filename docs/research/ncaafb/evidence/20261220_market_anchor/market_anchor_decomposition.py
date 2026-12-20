"""Fixed-parameter retrospective anchor decomposition, saved Shadow support only."""
import ast,hashlib,json,math,tempfile,zipfile,argparse,statistics
from pathlib import Path
from probability_replay import ARCHIVE,SOURCE,SOURCE_SHA,SHADOW,digest,require,rows,compare
from feature_probability_sensitivity import OLD_SHA,NEW_SHA,LEDGER_SHA,changes,indexed
NEAR_ZERO=1e-12 # Probability precision guard, not an eligibility threshold.
def implied(odds):return -odds/(100-odds) if odds<0 else 100/(100+odds)
def ratio(numerator,denominator):return None if abs(denominator)<=NEAR_ZERO else abs(numerator/denominator)
def stats(values):
 require(bool(values) and all(math.isfinite(x) for x in values),'Invalid summary population')
 return {'mean':statistics.mean(values),'median':statistics.median(values),'max':max(values),'min':min(values)}
def summarize(rs):
 return {'games':len(rs),'absolute_current_slope_contribution_pp':stats([abs(r['current_slope_contribution_pp']) for r in rs]),
 'absolute_old_slope_contribution_pp':stats([abs(r['old_slope_contribution_pp']) for r in rs]),
 'absolute_source_change_pp':stats([abs(r['source_change_pp']) for r in rs]),
 'source_to_current_magnitude_ratio':stats([r['source_to_current_ratio'] for r in rs if r['source_to_current_ratio'] is not None]) if any(r['source_to_current_ratio'] is not None for r in rs) else None,
 'near_zero_current_states':sum(r['source_to_current_ratio'] is None for r in rs),
 'source_change_exceeds_current_contribution':sum(r['source_to_current_ratio'] is not None and r['source_to_current_ratio']>1 for r in rs),
 'old_current_contribution_sign_reversals':sum(r['sign_reversal'] for r in rs),
 'max_abs_current_push_contribution_pp':max(abs(r['current_push_contribution_pp']) for r in rs),
 'mean_current_total_variation_pp':statistics.mean(r['current_total_variation_pp'] for r in rs)}
def audit(archive,originals):
 p=Path(originals)
 require(digest(archive)==ARCHIVE,'Archive hash mismatch')
 hashes={'dec15_features.csv':OLD_SHA,'features.csv':NEW_SHA,'all.csv':LEDGER_SHA,'run_receipt.json':'4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2'}
 for n,h in hashes.items():require(digest(p/n)==h,'Input hash mismatch: '+n)
 receipt=json.loads((p/'run_receipt.json').read_text());old,new=indexed(rows(p/'dec15_features.csv')),indexed(rows(p/'features.csv'))
 require(set(old)==set(new) and len(old)==48,'Feature population differs')
 for gid in old:require(tuple(old[gid][k] for k in ['week','a','h'])==tuple(new[gid][k] for k in ['week','a','h']),'Feature identity differs')
 ledger=rows(p/'all.csv');supported=[r for r in ledger if r['model_version']==SHADOW and r['p_win']];pairs={}
 require(len(supported)==68 and sum(not r['p_win'] for r in ledger)==321,'Saved support differs')
 for r in supported:
  pair=pairs.setdefault(r['event_id'],{});require(r['side'] not in pair,'Duplicate supported side');pair[r['side']]=r
 require(len(pairs)==34,'Saved game population differs')
 result=[];max_replay_error=0.;max_anchor_error=0.
 with zipfile.ZipFile(archive) as z,tempfile.TemporaryDirectory() as d:
  source=z.read(SOURCE);require(hashlib.sha256(source).hexdigest()==SOURCE_SHA,'Original source differs')
  base='sports/ncaafb/recovered/20261126/';manifest=json.loads(z.read(base+'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json'))
  for n in ['NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json',manifest['source_params'],manifest['output_file'],manifest['source_historical_features']]:
   dest=Path(d)/base/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(base+n))
  node=next(n for n in ast.parse(source.decode()).body if isinstance(n,ast.ClassDef) and n.name=='FrozenShadow');env=dict(Path=Path,hashlib=hashlib,json=json,math=math)
  exec(compile(ast.Module(body=[node],type_ignores=[]),'<pinned FrozenShadow>','exec'),env);model=env['FrozenShadow'](d)
  for gid,pair in sorted(pairs.items()):
   require(set(pair)=={'Away','Home'} and gid in old,'Missing supported pair or feature');a,h=pair['Away'],pair['Home']
   line,ao,ho=map(float,[a['line'],a['odds'],h['odds']]);require(line==-float(h['line']),'Paired line mismatch')
   anchor=tuple(map(float,model.predict(line,ao,ho,0.)))
   before=tuple(map(float,model.predict(line,ao,ho,float(old[gid]['slope_diff']))))
   current=tuple(map(float,model.predict(line,ao,ho,float(new[gid]['slope_diff']))))
   d0,t0=changes(anchor,before);d1,t1=changes(anchor,current);ds,ts=changes(before,current)
   max_replay_error=max(max_replay_error,compare(a,current),compare(h,(current[2],current[1],current[0])))
   fair=implied(ao)/(implied(ao)+implied(ho));anchor_error=abs(anchor[0]/(anchor[0]+anchor[2])-fair);require(anchor_error<1e-10,'Market anchor identity fails');max_anchor_error=max(max_anchor_error,anchor_error)
   require(max(abs((y-x)-z) for x,y,z in zip(d0,d1,ds))<1e-12,'Decomposition identity fails')
   s0,s1=d0[0],d1[0]
   result.append({'event_id':gid,'matchup':a['matchup'],'line_type':'WHOLE' if line.is_integer() else 'HALF','away_line':line,'away_odds':ao,'home_odds':ho,
    'anchor_vector':anchor,'old_vector':before,'current_vector':current,'anchor_decisive_away_probability':fair,
    'old_slope_contribution_pp':100*s0,'current_slope_contribution_pp':100*s1,'source_change_pp':100*ds[0],
    'current_push_contribution_pp':100*d1[1],'current_total_variation_pp':100*t1,'source_total_variation_pp':100*ts,
    'source_to_current_ratio':ratio(ds[0],s1),'sign_reversal':bool(s0*s1<0 and abs(s0)>NEAR_ZERO and abs(s1)>NEAR_ZERO)})
 return {'analysis':'N19-3g market-anchor versus original slope contribution','input_sha256':hashes,'archive_sha256':ARCHIVE,'shadow_source_sha256':SOURCE_SHA,'model_id':SHADOW,
 'anchor_definition':'Same frozen key-aware distribution and paired-price anchor with zero raw-slope shift; not an independent market model.',
 'fixed_parameters':{'beta':model.beta,'sigma':model.sd,'key3':model.k3,'key7':model.k7},'overall':summarize(result),
 'by_line_type':{k:summarize([r for r in result if r['line_type']==k]) for k in ['WHOLE','HALF']},'rows':result,
 'max_current_saved_error':max_replay_error,'max_decisive_anchor_error':max_anchor_error,'near_zero_probability_guard':NEAR_ZERO,
 'feature_cutoff':receipt['feature_cutoff'],'source_observed':receipt['observed'],'quote_as_of':receipt['first_quote_utc'],'score_utc':receipt['score_utc'],
 'missing_probability_rows_preserved':321,'totals_rows_outside_experiment':1,'probability_model_fits':0,'new_performance_games':0,'prospective_admissions':0,
 'limitations':['Fixed34-game counterfactual decomposition; no independent benchmark or outcomes evaluation.','Observed source-change ratio is not a calibrated uncertainty interval or an eligibility criterion.','Retrospective feature cutoff and postseason extrapolation remain unresolved.','No missing probabilities,quotes or training records reconstructed;original forecasts unchanged.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive',required=True);p.add_argument('--originals',required=True);p.add_argument('--output',required=True);a=p.parse_args();r=audit(a.archive,a.originals)
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
