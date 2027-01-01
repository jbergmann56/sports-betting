"""Pinned tracker label/ID inventory; not original execution certification."""
import json,hashlib,collections
from pathlib import Path
from zipfile import ZipFile
import openpyxl
from scripts.research.ncaafb_2023_source_audit import read_pinned,LAYER,PINS,game_id
PIN='4427cfe901790fabe22d2f4467fc1a987d72ca22e1b145bb7c10713839696785'
PATH='tracker5_originals/NCAAFB_VALIDATION_TRACKER.xlsx'
TIMING=['CaptureUTC','KickoffUTC','FeatureCutoffUTC','EvidenceRef']
def extract(w):
    h=w['History'];headers=[c.value for c in h[4]]
    required=['Season','Game ID','Test fold']
    if not all(k in headers for k in required):raise ValueError('history schema mismatch')
    history=[]
    for row in list(h.rows)[4:]:
        vals=[c.value for c in row]
        if isinstance(vals[0],(int,float)):
            d=dict(zip(headers,vals));history.append({'sheet_row':row[0].row,'season':int(d['Season']),'game_id':game_id(d['Game ID']),'fold_label':d['Test fold']})
    s=w['Register'];rh=[c.value for c in s[4]]
    if not all(k in rh for k in ['GameID','Season','VerifiedRegistration',*TIMING]):raise ValueError('register schema mismatch')
    register=[]
    for row in list(s.rows)[4:]:
        vals=[c.value for c in row]
        if isinstance(vals[0],(int,float)):
            d=dict(zip(rh,vals));register.append({'sheet_row':row[0].row,'game_id':game_id(d['GameID']),'season':int(d['Season']),
              'verified_registration_label':d['VerifiedRegistration'],'status':d['Status'],'model_version':d['ModelVersion'],
              'timing_evidence_present':{k:d[k] is not None and str(d[k]).strip()!='' for k in TIMING}})
    return history,register

def analyze(history,register,layer):
    counts=collections.Counter((r['season'],r['fold_label']) for r in history)
    ids=collections.Counter(r['game_id'] for r in history)
    buckets=collections.defaultdict(set)
    for r in history:buckets[r['fold_label']].add(r['game_id'])
    pairs=[];labels=sorted(buckets)
    for i,a in enumerate(labels):
        for b in labels[i+1:]:pairs.append({'label_a':a,'label_b':b,'shared_ids':sorted(buckets[a]&buckets[b])})
    li={game_id(r['Source Game ID']):r for r in layer}
    if len(li)!=len(layer):raise ValueError('duplicate layer identity')
    matches=[];missing=[]
    for r in history:
        if r['season']!=2023:continue
        if r['game_id'] not in li:missing.append(r['game_id']);continue
        x=li[r['game_id']];matches.append({**r,'layer_note':x['Reconstruction Notes'],'layer_division':x['Division Source']})
    return {'history_rows':len(history),'history_unique_ids':len(ids),'duplicate_ids':{k:v for k,v in ids.items() if v>1},
            'fold_counts':[{'season':y,'label':f,'rows':n} for (y,f),n in sorted(counts.items())],
            'cross_label_overlaps':pairs,'history_membership_labels':history,'matched_2023':matches,'missing_2023_ids':missing,
            'matched_note_counts':dict(collections.Counter(r['layer_note'] for r in matches)),
            'register_rows':register,'register_timing_coverage':{k:sum(r['timing_evidence_present'][k] for r in register) for k in TIMING},
            'register_verified_label_counts':dict(collections.Counter(r['verified_registration_label'] for r in register))}
def run(path=PATH):
    b=Path(path).read_bytes();sha=hashlib.sha256(b).hexdigest()
    if sha!=PIN:raise ValueError('tracker hash mismatch')
    original=read_pinned('s2023_originals/Gambling/'+LAYER,PINS[LAYER])
    w=openpyxl.load_workbook(path,data_only=False)
    try:
        history,register=extract(w);r=analyze(history,register,original['rows'])
        r['sheets']=[{'name':s.title,'rows':s.max_row,'columns':s.max_column,'state':s.sheet_state,'formula_count':sum(c.data_type=='f' for row in s for c in row)} for s in w]
        r['source_note']=w['History']['A47'].value;r['review_classification']=w['Review']['A14'].value
        r['defined_names']=list(w.defined_names);r['external_links']=len(w._external_links)
    finally:w.close()
    with ZipFile(path) as z:r['raw_core_properties_present']='docProps/core.xml' in z.namelist()
    r.update(source={'filename':Path(path).name,'sha256':sha,'bytes':len(b),'library_saved_at':'2026-10-23T22:22:20.440030Z'},layer_sha256=PINS[LAYER],night='2026-12-31',slot='05:00 January1',evidence_class='retrospective archived split labels and ID linkage only',executed_membership_verified=False,independent_pregame_timing_verified=False,authority_changed=False)
    return r
if __name__=='__main__':
    r=run();Path('docs/research/ncaafb/evidence/validation_tracker_membership_20270101_0500.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ['history_rows','history_unique_ids','duplicate_ids','fold_counts','cross_label_overlaps','matched_note_counts','register_timing_coverage','register_verified_label_counts','sheets']},indent=2))
