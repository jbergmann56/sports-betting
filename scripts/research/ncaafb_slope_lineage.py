"""Bind stored slope candidates to prior forecast cells, without assigning p to slope."""
import csv,hashlib,json,math
from pathlib import Path
import sys

SAFE=['year','week','Away','Home','Away Line','Away SRS','Home SRS','Spread Diff','Away Slope','Home Slope']
def read_rows(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def finite(x):
    v=float(x)
    if not math.isfinite(v):raise ValueError('nonfinite')
    return v

def match_cell(cell,source):
    year,key,side,line,srs,spread=cell['identity']; y,w,away,home=key.split('|')
    candidates=[]
    for i,r in enumerate(source):
        if (r['year'],r['week'],r['Away'],r['Home'])!=(y,w,away,home):continue
        try:
            selected=finite(r['Away Line'])*(1 if side=='Away' else -1)
            values=[selected,finite(r['Away SRS'])-finite(r['Home SRS']),finite(r['Spread Diff'])]
            if any(abs(a-b)>1e-9 for a,b in zip(values,[line,srs,spread])):continue
            slopes=(finite(r['Away Slope']),finite(r['Home Slope']))
        except (ValueError,TypeError,KeyError):continue
        candidates.append(dict(source_csv_index0=i,stored_fields={k:r[k] for k in SAFE},stored_slope_pair=list(slopes)))
    pairs={tuple(r['stored_slope_pair']) for r in candidates}
    return dict(original_identity=cell['identity'],archived_p_min=cell['archived_p_min'],
        archived_p_max=cell['archived_p_max'],probability_variants=cell['distinct_probabilities'],
        matching_source_rows=len(candidates),distinct_stored_slope_pairs=len(pairs),candidates=candidates,
        p_to_slope_binding='UNRESOLVED_NO_ORIGINAL_ROW_INDEX_OR_RUNTIME',
        pairwise_candidate_edges=cell['distinct_probabilities']*len(candidates))

def run(clean,updated,prior):
    cp,up,pp=map(Path,[clean,updated,prior])
    source=read_rows(cp)
    updatedrows=read_rows(up)
    cells=json.loads(pp.read_text())['FINAL_LATE_PROSPECTIVE_AUDIT.csv']['varying_cells']
    results=[match_cell(c,source) for c in cells]
    feature_equal=len(source)==len(updatedrows) and all(all(a[k]==b[k] for k in SAFE) for a,b in zip(source,updatedrows))
    return dict(source_sha256=hashlib.sha256(cp.read_bytes()).hexdigest(),updated_sha256=hashlib.sha256(up.read_bytes()).hexdigest(),
        prior_evidence_sha256=hashlib.sha256(pp.read_bytes()).hexdigest(),source_rows=len(source),
        ordered_safe_feature_projection_identical_to_score_updated=feature_equal,
        target_cells=len(cells),cells_with_two_distinct_stored_slope_pairs=sum(x['distinct_stored_slope_pairs']==2 for x in results),
        total_candidate_edges=sum(x['pairwise_candidate_edges'] for x in results),
        uniquely_bound_probability_rows=0,independent_timing_certified=False,
        interpretation='Stored slope alternatives exist; no causal p-to-slope explanation or fit/chronology certification.',cells=results)

if __name__=='__main__':
    r=run(*sys.argv[1:4]);Path(sys.argv[4]).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k!='cells'},indent=2))
