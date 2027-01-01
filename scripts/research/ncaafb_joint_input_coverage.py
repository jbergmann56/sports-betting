"""Hash-pinned retrospective input availability; no fitting or imputation."""
import csv,json,math,hashlib
from pathlib import Path
from collections import defaultdict
from scripts.research.ncaafb_2023_source_audit import LAYER,PINS,game_id
GROUPS={'spread4':['Away Line','Spread Diff','Away SRS','Home SRS'],
        'spread6':['Away Line','Spread Diff','Away SRS','Home SRS','Away Slope','Home Slope'],
        'total2':['Total OFF','Over Under']}
FIELDS=list(dict.fromkeys(sum(GROUPS.values(),[])))

def present(v):
    if not v.strip():return False
    if not math.isfinite(float(v)):raise ValueError('nonfinite numeric input')
    return True

def cell(rows):
    out={'n':len(rows),'groups':{}}
    sets={}
    for name,fields in GROUPS.items():
        masks=defaultdict(list)
        for r in rows:
            mask=''.join('1' if present(r[f]) else '0' for f in fields)
            masks[mask].append(game_id(r['Source Game ID']))
        masks={k:sorted(v) for k,v in sorted(masks.items())}
        complete=masks.get('1'*len(fields),[]);sets[name]=set(complete)
        out['groups'][name]={'fields':fields,'complete':len(complete),'missing':len(rows)-len(complete),'masks':masks,'complete_ids':complete}
    out['joint_patterns']={}
    for r in rows:
        gid=game_id(r['Source Game ID']);k=''.join('1' if gid in sets[n] else '0' for n in GROUPS)
        out['joint_patterns'].setdefault(k,[]).append(gid)
    out['joint_patterns']={k:sorted(v) for k,v in sorted(out['joint_patterns'].items())}
    return out

def analyze(rows):
    ids=[game_id(r['Source Game ID']) for r in rows]
    if len(ids)!=len(set(ids)):raise ValueError('duplicate ID')
    for r in rows:
        if r['year']!='2023' or r['Reconstructed']!='Yes':raise ValueError('unexpected source population')
    notes=sorted({r['Reconstruction Notes'] for r in rows});divs=sorted({r['Division Source'] for r in rows})
    if len(rows)!=910 or len(notes)!=4 or len(divs)!=2:raise ValueError('population/strata changed')
    return {'population':cell(rows),'notes':{n:cell([r for r in rows if r['Reconstruction Notes']==n]) for n in notes},
            'divisions':{d:cell([r for r in rows if r['Division Source']==d]) for d in divs},
            'crossed_strata':[{'note':n,'division':d,**cell([r for r in rows if r['Reconstruction Notes']==n and r['Division Source']==d])} for n in notes for d in divs]}

def run(path):
    b=Path(path).read_bytes();h=hashlib.sha256(b).hexdigest()
    if h!=PINS[LAYER]:raise ValueError('source hash mismatch')
    rows=list(csv.DictReader(b.decode('utf-8-sig').splitlines()))
    result=analyze(rows)
    return {'source':{'filename':LAYER,'sha256':h,'bytes':len(b),'saved_at':'2026-09-11T17:44:20.760894Z'},'night':'2026-12-31','slot':'02:00 January 1','method':'finite numeric presence; missing-field mask 1=present in fields order; all strata retained; no outcome selection','evidence_class':'retrospective reconstructed source availability only','original_training_receipt_verified':False,'authority_changed':False,**result}
def compact(result):
    from copy import deepcopy
    out=deepcopy(result)
    pop=result['population'];notes=list(result['notes']);divs=list(result['divisions'])
    lookup={}
    for name,g in pop['groups'].items():
        for mask,ids in g['masks'].items():
            for gid in ids:lookup.setdefault(gid,{})[name]=mask
    for key in lookup:
        lookup[key]['note_index']=next(i for i,n in enumerate(notes) if any(key in ids for ids in result['notes'][n]['joint_patterns'].values()))
        lookup[key]['division_index']=next(i for i,d in enumerate(divs) if any(key in ids for ids in result['divisions'][d]['joint_patterns'].values()))
    out['membership_columns']=['source_game_id','note_index','division_index',*GROUPS]
    out['memberships']=[[k,lookup[k]['note_index'],lookup[k]['division_index'],*[lookup[k][n] for n in GROUPS]] for k in sorted(lookup)]
    for c in [out['population'],*out['notes'].values(),*out['divisions'].values(),*out['crossed_strata']]:
        for g in c['groups'].values():
            g['masks']={k:len(v) for k,v in g['masks'].items()};del g['complete_ids']
        c['joint_patterns']={k:len(v) for k,v in c['joint_patterns'].items()}
    return out

if __name__=='__main__':
    r=run('s2023_originals/Gambling/'+LAYER)
    Path('docs/research/ncaafb/evidence/joint_input_coverage_20270101_0200.json').write_text(json.dumps(compact(r),separators=(',',':'))+'\n')
    print(json.dumps({'population':{n:{k:v for k,v in g.items() if k in ['complete','missing']} for n,g in r['population']['groups'].items()},'strata':[{'note':c['note'],'division':c['division'],'n':c['n'],'counts':{n:g['complete'] for n,g in c['groups'].items()}} for c in r['crossed_strata']]},indent=2))
