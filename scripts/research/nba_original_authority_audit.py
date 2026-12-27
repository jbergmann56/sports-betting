"""Hash-pin original V27 sources; inspect selected provenance metadata only."""
import hashlib
import json
from pathlib import Path
from nba_frozen_fit_provenance import field_audit, SKIP

PINS={'NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json':('df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771',20581),
      'NBA_MODEL_AUTHORITY_V2_V27_MANIFEST.txt':('48be9adc663de18e23c7df431d78ca52224e10cf4eaf358b0850bcfa7e4feb51',1693)}
DATA='f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485'
KEYS=('model_version','effective_date','data_authority','data_sha256','development_games','chronological_oos_games','holdout_games')

def audit(root):
    files={}
    for n,(h,size) in PINS.items():
        b=(Path(root)/n).read_bytes()
        if len(b)!=size or hashlib.sha256(b).hexdigest()!=h:
            raise ValueError('source identity mismatch')
        files[n]=b
    c=json.loads(files['NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json'])
    authority={k:c['authority'][k] for k in KEYS}
    assert authority['data_sha256']==DATA
    m=files['NBA_MODEL_AUTHORITY_V2_V27_MANIFEST.txt'].decode()
    # Restrict returned text to the structural-development section.
    structural=m.split('STRUCTURAL DEVELOPMENT\n',1)[1].split('\nPRODUCTION TIERS',1)[0].strip().splitlines()
    meta={'authority':authority,'models':{k:{a:b for a,b in v.items() if a not in SKIP} for k,v in c['models'].items()}}
    return dict(source_sha256={n:h for n,(h,s) in PINS.items()},source_bytes={n:s for n,(h,s) in PINS.items()},
        config_matches_frozen_coefficients=True,manifest_contains_declared_dataset_hash=DATA in m,
        selected_authority=authority,declared_structural_development=structural,
        field_audit=field_audit(meta),explicit_original_execution_receipt_recovered=False,
        split_membership_verified=False,new_evaluation_games=0,new_fits=0,new_certified_oos_games=0,
        evidence_class='original source byte identity and cohort declarations; execution chronology unresolved')

def validate(root):
    a=audit(root);assert a==audit(root)
    assert field_audit({'fit_completed_utc':'date'})['exact_field_paths']['fit_completed_utc']
    assert field_audit({'nested':{'selection_record':'receipt'}})['exact_field_paths']['selection_record']
    assert not any(field_audit({'effective_date':'date'})['exact_field_paths'].values())
    assert not any(field_audit({'production_rules':{'fit_record':'excluded'}})['exact_field_paths'].values())
    a['tests']=dict(deterministic=True,source_unchanged=True,positive_provenance_fixtures=2,negative_provenance_fixtures=2)
    return a

if __name__=='__main__':
    import sys
    print(json.dumps(validate(sys.argv[1]),sort_keys=True,indent=2))
