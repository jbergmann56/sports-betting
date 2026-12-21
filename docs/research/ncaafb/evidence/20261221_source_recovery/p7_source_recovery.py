"""Source representation and training-population audit. Never imports source modules."""
import argparse,ast,csv,hashlib,json
from pathlib import Path
from collections import defaultdict,Counter
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_text())
def rows(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def representations(b,expected):
 lf=b.replace(b'\r\n',b'\n');crlf=lf.replace(b'\n',b'\r\n')
 return {'retrieved_sha256':digest(b),'lf_sha256':digest(lf),'crlf_sha256':digest(crlf),'bom_lf_sha256':digest(b'\xef\xbb\xbf'+lf),'bom_crlf_sha256':digest(b'\xef\xbb\xbf'+crlf),'expected_sha256':expected,'retrieved_matches':digest(b)==expected,'crlf_representation_matches':digest(crlf)==expected,'any_checked_representation_matches':expected in {digest(lf),digest(crlf),digest(b'\xef\xbb\xbf'+lf),digest(b'\xef\xbb\xbf'+crlf)}}
def population(rs):
 groups=defaultdict(dict)
 for r in rs:
  key=(int(r['year']),r['event']);require(r['market'] not in groups[key],'Duplicate event/market');groups[key][r['market']]=r
 for g in groups.values():require(set(g)=={'Moneyline','Spread','Total'},'Incomplete event markets')
 return {year:{event for y,event in groups if y==year} for year in sorted({k[0] for k in groups})}
def audit():
 lock=read(Path('new_sources/phase7/lock.json'));receipt=read(Path('dependencies/p6verified_receipt.json'))
 require(digest(Path('new_sources/phase7/lock.json').read_bytes())=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','Lock hash')
 require(digest(Path('dependencies/p6verified_receipt.json').read_bytes())==lock['phase6_receipt'],'P6 receipt')
 source={}
 for name,h in lock['code'].items():
  p=Path('recovered_code')/name;ast.parse(p.read_text());source[name]=representations(p.read_bytes(),h);require(source[name]['crlf_representation_matches'],'P7 source representation')
 manifest=Path('p6_branch_code/ncaafb_p6_inputs.json');source[manifest.name]=representations(manifest.read_bytes(),receipt['inputs'][manifest.name]);require(source[manifest.name]['crlf_representation_matches'],'Manifest representation')
 for name in ['ncaafb_p6.py','ncaafb_p6_check.py','ncaafb_p6_report.py']:
  p=Path('p6_branch_code')/name;ast.parse(p.read_text());source[name]=representations(p.read_bytes(),receipt['inputs'][name])
 pins=read(manifest);inputs={}
 for name,h in pins.items():
  p=Path('historical_inputs')/name;require(digest(p.read_bytes())==h,'Historical input hash');inputs[name]={'sha256':h,'rows':len(rows(p))}
 a=Path('training_evidence/p6_validation.csv');b=Path('training_evidence/p7_season_tests.csv')
 require(digest(a.read_bytes())==receipt['outputs']['validation.csv'],'P6 validation hash');require(digest(b.read_bytes())==lock['hashes']['season_tests.csv'],'P7 tests hash')
 p6=population(rows(a));p7=population(rows(b));overlap={str(y):p6[y]==p7[y] for y in set(p6)&set(p7)};require(all(overlap.values()),'Overlapping test identity mismatch')
 calpath=Path('new_sources/phase7/calibration.json');require(digest(calpath.read_bytes())==lock['hashes']['calibration.json'],'Calibration hash');cal=read(calpath);folds={}
 for target,c in cal.items():
  expected_years=sorted(y for y in p6 if y<int(target));n=sum(len(p6[y]) for y in expected_years)
  require(c['train_years']==expected_years and c['games']==n,'Fold metadata/population mismatch')
  folds[target]={'declared_years':c['train_years'],'declared_games':c['games'],'authenticated_prior_event_count':n,'training_tuple_digest_reproduced':False}
 return {'analysis':'N20-3b6 branch source recovery and population audit','source_representations':source,'historical_inputs':inputs,'p6_validation_rows':len(rows(a)),'p7_season_rows':len(rows(b)),
 'p6_unique_events_by_year':{str(k):len(v) for k,v in p6.items()},'p7_unique_events_by_year':{str(k):len(v) for k,v in p7.items()},'overlapping_year_event_sets_equal':overlap,'folds':folds,
 'source_modules_executed':False,'models_fit':0,'new_outcome_games':0,'prospective_admissions':0,'exact_p6_runtime_bytes_resolved':False,'historical_feature_chronology_certified':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();r=audit()
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
