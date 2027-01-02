"""Read-only fixed December14 feature-to-forecast arithmetic audit."""
import csv
import io
import json
import math
import zipfile
from scripts.research.nba_november_parameter_replay import predict,sha

SOURCE='70b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95'
ARCHIVE='52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65'
COEF='df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771'
FILES={'run_manifest.json','forecasts.csv','forecasts_r3.csv','features_r3.csv','features_r4.csv'}
OUTPUTS=(('spread_structural','Model_Home_Margin',False,1e-9),
         ('total_structural','Predicted_Total',False,1e-9),
         ('moneyline_structural','Structural_Home_Win_P',True,1e-12))


def valid_probability(value):
    if not math.isfinite(value) or not 0<value<1:
        raise ValueError('Invalid saved structural probability')
    return value


def audit(files,source_raw,archive_raw):
    if set(files)!=FILES or sha(source_raw)!=SOURCE or sha(archive_raw)!=ARCHIVE:
        raise ValueError('Original source/whitelist mismatch')
    source=json.loads(source_raw);pins=source['source_sha256']
    for name,raw in files.items():
        if sha(raw)!=pins[name]: raise ValueError('Original model file hash mismatch')
    candidates=source['candidates'];ids={c['candidate_sha256'] for c in candidates}
    if len(candidates)!=11 or len(ids)!=11: raise ValueError('Fixed cohort mismatch')
    coefficients={};coefpins={}
    with zipfile.ZipFile(io.BytesIO(archive_raw)) as z:
        for model in ('r3','r4'):
            path='platform/live_platform/frozen_'+model+'/data/v27_coefficients.json'
            raw=z.read(path)
            if sha(raw)!=COEF: raise ValueError('Frozen coefficient mismatch')
            coefficients[model]=json.loads(raw)['models'];coefpins[path]=sha(raw)
    groups=[];imputed=0;target_links=0
    def table(name): return list(csv.DictReader(io.StringIO(files[name].decode('utf-8-sig'))))
    def identity(r): return sha(json.dumps((r['Date'],r['Away'],r['Home']),separators=(',',':')).encode())
    for model,filename in (('r3','forecasts_r3.csv'),('r4','forecasts.csv')):
        forecasts={}
        for r in table(filename): forecasts.setdefault(identity(r),[]).append(r)
        features=table('features_'+model+'.csv');byid={identity(r):r for r in features}
        if len(features)!=len(byid) or set(byid)!=ids or set(forecasts)!=ids:
            raise ValueError('Saved feature/forecast population mismatch')
        for name,field,logistic,tolerance in OUTPUTS:
            deltas=[];linkdeltas=[]
            for cid in sorted(ids):
                row=byid[cid];rr=forecasts[cid]
                if len(rr)!=3: raise ValueError('Market-row coverage mismatch')
                values={float(r[field]) for r in rr}
                if len(values)!=1 or not all(math.isfinite(v) for v in values):
                    raise ValueError('Inconsistent saved structural field')
                original=next(iter(values));saved=float(row[field])
                if logistic:
                    valid_probability(original);valid_probability(saved)
                if not math.isfinite(saved): raise ValueError('Invalid feature-file forecast target')
                feature={k[2:]:v for k,v in row.items() if k.startswith('f_')}
                if len(feature)!=28: raise ValueError('Feature column count mismatch')
                value,n=predict(feature,coefficients[model][name],logistic);imputed+=n
                delta=abs(value-original);link=abs(saved-original);target_links+=1
                if delta>tolerance or link>tolerance: raise ValueError('Structural forecast reproduction mismatch')
                deltas.append(delta);linkdeltas.append(link)
            groups.append({'model':model,'output':name,'n':len(deltas),'passed':sum(d<=tolerance for d in deltas),
                           'max_absolute_difference':max(deltas),'max_saved_target_link_difference':max(linkdeltas),
                           'tolerance':tolerance})
    return {'evidence_class':'DEC14_SAVED_FEATURE_TO_FROZEN_FORECAST_ARITHMETIC',
            'source_manifest_sha256':SOURCE,'coefficient_archive_sha256':ARCHIVE,'coefficient_sha256':COEF,
            'original_model_source_sha256':{n:sha(v) for n,v in sorted(files.items())},'coefficient_source_pins':coefpins,
            'candidate_games':11,'model_game_pairs':22,'forecast_checks':sum(g['n'] for g in groups),
            'passed_forecast_checks':sum(g['passed'] for g in groups),'saved_target_link_checks':target_links,
            'imputed_feature_uses':imputed,'groups':groups,'passed':True,
            'independent_history_feature_reconstruction':False,'new_error_return_evaluation_games':0,
            'new_certified_oos_games':0,'outcomes_accessed':False}


def validate(files,source_raw,archive_raw):
    result=audit(files,source_raw,archive_raw)
    if result!=audit(files,source_raw,archive_raw): raise AssertionError('Nonrepeatable parameter audit')
    rejections=0
    bad=dict(files);bad['features_r3.csv']+=b'changed'
    for f,s,z in ((bad,source_raw,archive_raw),(files,source_raw+b' ',archive_raw),(files,source_raw,archive_raw+b'changed')):
        try: audit(f,s,z)
        except ValueError: rejections+=1
        else: raise AssertionError('Altered source accepted')
    toy={'intercept':1.,'features':[{'Feature':'x','Imputer_Median':4.,'Scaler_Mean':2.,'Scaler_Scale':2.,'Coefficient_Standardized':3.}]}
    if predict({'x':'6'},toy)!=(7.,0) or predict({'x':''},toy)!=(4.,1): raise AssertionError('Analytical linear/median fixture')
    if abs(predict({'x':'6'},toy,True)[0]-1/(1+math.exp(-7)))>1e-15: raise AssertionError('Analytical logistic fixture')
    for row,scale in (({},2.),({'x':'6'},0.),({'x':'inf'},2.)):
        m=json.loads(json.dumps(toy));m['features'][0]['Scaler_Scale']=scale
        try: predict(row,m)
        except ValueError: rejections+=1
        else: raise AssertionError('Invalid feature/scale accepted')
    for value in (0.,1.,float('nan')):
        try: valid_probability(value)
        except ValueError: rejections+=1
        else: raise AssertionError('Invalid probability accepted')
    result['tests']={'repeatability':True,'negative_rejections':rejections,'analytical_fixture_checks':3}
    return result
