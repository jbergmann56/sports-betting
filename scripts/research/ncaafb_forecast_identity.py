"""Audit preserved forecast identities and visible-input probability variation."""
import csv, hashlib, json, math
from collections import defaultdict
from pathlib import Path
import sys

FIELDS=['test_year','game_key','side','Team line','SRS_diff','Spread Diff']

def audit(records):
    unique={tuple(sorted(r.items())):r for r in records}
    groups=defaultdict(list); excluded=0
    for r in unique.values():
        try:
            p=float(r['prob'])
            vals=[float(r[k]) for k in ['Team line','SRS_diff','Spread Diff']]
            if not all(math.isfinite(x) for x in vals+[p]) or not 0<=p<=1:
                raise ValueError('nonfinite or outside range')
            if not r['game_key'] or r['side'] not in ['Away','Home']:
                raise ValueError('missing identity')
            key=(r['test_year'],r['game_key'],r['side'],*vals)
            groups[key].append(p)
        except (KeyError,ValueError,TypeError):excluded+=1
    conflicts=[]
    for k,ps in groups.items():
        span=max(ps)-min(ps)
        if span>1e-10:
            conflicts.append(dict(identity=list(k),records=len(ps),distinct_probabilities=len(set(ps)),
                                  archived_p_min=min(ps),archived_p_max=max(ps),span=span))
    return dict(raw_rows=len(records),distinct_complete_rows=len(unique),exact_duplicate_rows=len(records)-len(unique),
        excluded_distinct_rows=excluded,eligible_distinct_rows=sum(map(len,groups.values())),
        visible_input_cells=len(groups),varying_probability_cells=len(conflicts),
        rows_in_varying_cells=sum(r['records'] for r in conflicts),
        max_probability_span=max((r['span'] for r in conflicts),default=0),
        varying_cells=sorted(conflicts,key=lambda r:r['span'],reverse=True),
        interpretation='Visible inputs only; unexported features, calibrator/version and fit identities unknown. No nondeterminism or leakage certification.')

def run(root):
    result={}
    for name in ['FINAL_EARLY_PROSPECTIVE_AUDIT.csv','FINAL_LATE_PROSPECTIVE_AUDIT.csv']:
        p=Path(root)/name
        with p.open() as f:records=list(csv.DictReader(f))
        result[name]=dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),**audit(records))
    return result

if __name__=='__main__':
    r=run(sys.argv[1]);Path(sys.argv[2]).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({n:{k:v for k,v in d.items() if k!='varying_cells'} for n,d in r.items()},indent=2))
