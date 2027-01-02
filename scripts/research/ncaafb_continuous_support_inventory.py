"""Read-only archived input linkage and posterior representation validation."""
import ast,csv,hashlib,io,json,math,zipfile
from pathlib import Path
PIN='021852c4f025e4696f6b6161daae37347edee8d8e430a72201a7af45f0683b2e'
P='continuous_scoring_oct23/'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(c,m):
 if not c:raise ValueError(m)
def posterior(b):
 r=list(csv.DictReader(io.StringIO(b.decode())));need(set(r[0])=={'Intercept','Slope','PosteriorWeight'},'posterior schema')
 v=[tuple(float(x[k]) for k in ['Intercept','Slope','PosteriorWeight']) for x in r]
 need(all(all(math.isfinite(x) for x in row) and row[2]>=0 for row in v),'invalid posterior number/weight')
 pairs={(a,b) for a,b,w in v};aa={a for a,b,w in v};bb={b for a,b,w in v}
 need(len(pairs)==len(v)==len(aa)*len(bb),'posterior grid duplicate/incomplete')
 total=math.fsum(w for a,b,w in v);need(abs(total-1)<1e-12,'posterior weight sum')
 return {'rows':len(v),'intercept_nodes':len(aa),'slope_nodes':len(bb),'weight_sum':total,'complete_cartesian_grid':True,'negative_or_nonfinite_weights':0}
def audit(raw):
 need(sha(raw)==PIN,'source pin');z=zipfile.ZipFile(io.BytesIO(raw));names=z.namelist();need(len(names)==len(set(names)),'duplicate member')
 manifest=json.loads(z.read(P+'source_hashes.json'));safe=[]
 for path,h in manifest.items():
  need('/outputs/' in path,'source path mapping');n=path.split('/outputs/',1)[1]
  need(n in names and sha(z.read(n))==h,'input manifest mismatch');safe.append({'path':n,'sha256':h})
 deps=['slope_calibration_oct23/frozen_primary_population.csv','segmentation_scoring_oct23/scored_slate.csv','slope_calibration_oct23/frozen_comparison.json','slope_calibration_oct23/diagnostic_current_probabilities.csv']
 code=ast.parse(z.read(P+'score.py'));calls=[x for x in ast.walk(code) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='fit']
 fit_nodes=[x.args[0].value for x in calls if x.args and isinstance(x.args[0],ast.Constant)]
 need(fit_nodes==[120],'unexpected archived fit call')
 pb=z.read(P+'posterior_quadrature.csv');post=posterior(pb)
 missing=['slope_calibration_oct23/'+n for n in ['analyze.py','outer_predictions.csv','training_prequential_predictions.csv','nested_choices.csv'] if 'slope_calibration_oct23/'+n not in names]
 return {'night':'2027-01-01','slot_date':'2027-01-02','slot':'04:00','archive':{'filename':'NCAAFB_CONTINUOUS_SCORING_SUPPORT.zip','bytes':len(raw),'sha256':sha(raw),'members':len(names)},'input_hash_links':safe,'immediate_dependencies_present':[n for n in deps if n in names],'immediate_dependencies_missing':[n for n in deps if n not in names],
 'archived_fit_call_nodes':fit_nodes,'archived_code_executed':False,'posterior':dict(post,sha256=sha(pb)),
 'referenced_outer_analysis_members_missing':missing,'member_hashes':{n:sha(z.read(n)) for n in names},'original_august_producer_verified':False,'independent_chronology_certified':False,'new_probability_scores':0,'fits_executed':0,'bootstrap_replays':0,'authority_changed':False}
def inputs():return next(Path('continuous4_originals').rglob('*.zip')).read_bytes()
if __name__=='__main__':
 r=audit(inputs());Path('docs/research/ncaafb/evidence/continuous_support_inventory_20270102_0400.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='member_hashes'},indent=2))
