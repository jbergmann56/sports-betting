"""Read-only export provenance and missing-state preservation audit."""
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path

FIELDS=['event_id','espn_id','start_utc','model_version','model_market','side','selection','line','odds','quote_id','quote_as_of_utc','received_utc','score_utc','p_win','p_push','p_loss','conditional_probability','conditional_ev','status','production']
NUMERIC={'p_win','p_push','p_loss','conditional_probability','conditional_ev'}
def sha(b):return hashlib.sha256(b).hexdigest()
def signature(row):
    values=[]
    for k in FIELDS:
        v=row.get(k)
        if v in ('',None):v=None
        elif k in NUMERIC:
            v=float(v)
            if not math.isfinite(v):raise ValueError('nonfinite value')
            if k!='conditional_ev' and not 0<=v<=1:raise ValueError('invalid probability')
        values.append(v)
    return json.dumps(values,separators=(',',':'))

def compare(original,presentation):
    a=Counter(map(signature,original));b=Counter(map(signature,presentation))
    if a-b:raise ValueError('original projection missing or altered')
    return {'original_rows':len(original),'presentation_rows':len(presentation),'original_rows_preserved':sum((a&b).values()),'additional_presentation_rows':sum((b-a).values()),'normalization':'Only empty/missing to null and finite numeric-string probabilities/conditional EV to float; no missing probability filled.','original_projection_sha256':sha(json.dumps(sorted(a.items())).encode())}

def audit():
    result={'task':'N25-2c','night':'2026-12-25','exports':[],'new_admitted_games':0,'quarantine':'RETAINED','performance_recomputed':False}
    for day in ('22','23'):
        rb=Path('dec'+day+'_receipt.json').read_bytes();receipt=json.loads(rb)
        ob=Path('orig'+day+'_export.json').read_bytes();pb=Path('export'+day+'.json').read_bytes()
        expected=receipt['files']['original_r13/complete_export.json']
        if sha(ob)!=expected:raise ValueError('original export pin mismatch')
        o=json.loads(ob)['rows'];p=json.loads(pb)['rows'];row=compare(o,p)
        target=[r for r in o if str(r.get('espn_id'))=='401874411']
        row.update(day='2026-12-'+day,receipt_sha256=sha(rb),original_sha256=sha(ob),presentation_sha256=sha(pb),presentation_is_pinned_original=sha(pb)==expected,original_events=len({r['espn_id'] for r in o}),target_rows=len(target),target_starts=sorted({r['espn_start'] for r in target}),target_score_clocks=sorted({r['score_utc'] for r in target}))
        result['exports'].append(row)
    vb=Path('view21.csv').read_bytes();v=list(csv.DictReader(vb.decode('utf-8-sig').splitlines()));t=[r for r in v if r['espn_id']=='401874411']
    result['view']={'sha256':sha(vb),'rows':len(v),'target_rows':len(t),'target_starts':sorted({r['espn_start'] for r in t}),'target_score_clocks':sorted({r['score_utc'] for r in t}),'receipt_bound':False,'limits':'Derived view, no separate body receipt recovered; not source-admitted.'}
    return result

if __name__=='__main__':print(json.dumps(audit(),indent=2,sort_keys=True))
