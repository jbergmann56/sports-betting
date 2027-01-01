"""Trace saved reconstructed 2023 inputs through two later master versions.

Whitelisted fields only; no account/outcome exports, fits or execution claims.
"""
import csv,json,hashlib
from pathlib import Path
from decimal import Decimal
from collections import Counter
from scripts.research.ncaafb_2023_source_audit import game_id,LAYER,PINS
from scripts.research.ncaafb_joint_input_coverage import FIELDS
SOURCES={
 'layer':('s2023_originals/Gambling/'+LAYER,PINS[LAYER]),
 'reconstructed':('master3_originals/Gambling/NCAAFB_DB_MASTER_WITH_2023_RECONSTRUCTED.csv','b5dd08e5eafca507309ec2f10dd16e8a1aa3a6448f3a12c4333c07f6b21dcf0f'),
 'authoritative':('master3_originals/Gambling/NCAAFB_DB_MASTER_CURRENT_AUTHORITATIVE.csv','97075a9200f4041a52c61581b147971e585fad6cb17a1b32c55eb4a9d9c3e3f3')}
LABELS=['Reconstruction Notes','Division Source','Reconstructed']
def numeric(value):
    if not value.strip():return None
    n=Decimal(value)
    if not n.is_finite():raise ValueError('nonfinite numeric value')
    return n

def index(rows):
    out={}
    for r in rows:
        k=game_id(r['Source Game ID'])
        if k in out:raise ValueError('duplicate Source Game ID; no automatic selection')
        out[k]=r
    return out

def compare(base,other):
    a,b=index(base),index(other);shared=sorted(set(a)&set(b));diff=[];text_changes=[];labeldiff=[]
    for k in shared:
        for f in FIELDS:
            x,y=a[k][f],b[k][f]
            if x!=y:text_changes.append({'id':k,'field':f,'layer':x,'master':y})
            if numeric(x)!=numeric(y):diff.append({'id':k,'field':f,'layer':x,'master':y})
        for f in LABELS:
            if a[k][f]!=b[k][f]:labeldiff.append({'id':k,'field':f,'layer':a[k][f],'master':b[k][f]})
    strata=[]
    for note in sorted({r['Reconstruction Notes'] for r in base}):
        ids=[k for k in shared if a[k]['Reconstruction Notes']==note]
        strata.append({'note':note,'matched_ids':ids,'n':len(ids),'numeric_conflicts':sum(d['id'] in ids for d in diff),'label_conflicts':sum(d['id'] in ids for d in labeldiff)})
    return {'layer_rows':len(base),'master_2023_rows':len(other),'matched':len(shared),'layer_only':sorted(set(a)-set(b)),'master_only':sorted(set(b)-set(a)),
            'id_text_differences':sum(a[k]['Source Game ID']!=b[k]['Source Game ID'] for k in shared),'numeric_cells_checked':len(shared)*len(FIELDS),'numeric_difference_count':len(diff),'numeric_difference_ids':len({d['id'] for d in diff}),'numeric_difference_fields':dict(Counter(d['field'] for d in diff)),'max_absolute_numeric_difference':str(max([abs(numeric(d['layer'])-numeric(d['master'])) for d in diff if numeric(d['layer']) is not None and numeric(d['master']) is not None] or [Decimal(0)])),'missingness_changes':sum((numeric(d['layer']) is None)!=(numeric(d['master']) is None) for d in diff),'numeric_conflicts':diff,'text_differences':text_changes,'label_conflicts':labeldiff,
            'note_strata':strata,'division_counts':dict(Counter(r['Division Source'] for r in other))}

def load_pinned(path,pin):
    b=Path(path).read_bytes();h=hashlib.sha256(b).hexdigest()
    if h!=pin:raise ValueError('source hash mismatch')
    rows=list(csv.DictReader(b.decode('utf-8-sig').splitlines()))
    selected=[r for r in rows if r.get('year','') and Decimal(r['year'])==2023]
    return selected,{'filename':Path(path).name,'sha256':h,'bytes':len(b),'full_rows':len(rows),'columns':len(rows[0]),'selected_2023_rows':len(selected)}

def run():
    data={k:load_pinned(*v) for k,v in SOURCES.items()}
    return {'night':'2026-12-31','slot':'03:00 January1','fields':FIELDS,'files':{k:v[1] for k,v in data.items()},
            'comparisons':{k:compare(data['layer'][0],data[k][0]) for k in ['reconstructed','authoritative']},
            'evidence_class':'retrospective version/propagation diagnostic, not executed fit evidence','original_execution_verified':False,'independent_pregame_timing_verified':False,'authority_changed':False,'modeldata_import_claim':False}
if __name__=='__main__':
    r=run();Path('docs/research/ncaafb/evidence/master_2023_crosswalk_20270101_0300.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:{f:v[f] for f in ['matched','numeric_cells_checked','numeric_difference_count','numeric_difference_ids','numeric_difference_fields','max_absolute_numeric_difference','missingness_changes']} for k,v in r['comparisons'].items()},indent=2))
