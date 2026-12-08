"""Content-addressed completed NFL runs; no database or wagering authority.
Historical import never establishes prospective provenance. Local clock readings
are execution context, not authenticated market observations or trusted timestamps.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import shutil
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = 'NFL_SCORING_ARCHIVE_V1'
REQUIRED = {'ledger.csv','betsheet.xlsx','pasted_odds.csv','positive_signals.csv','all_contracts.csv'}
OPTIONAL = {'chat_view.json','board_comparison.csv','board_comparison.json'}
ROLES = {'CHAMPION','CHALLENGER'}

def sha(data): return hashlib.sha256(data).hexdigest()
def canonical(x): return (json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
def now(): return datetime.now(timezone.utc).isoformat()
def timestamp(s):
    t=datetime.fromisoformat(s.replace('Z','+00:00'))
    if t.tzinfo is None: raise ValueError('Offset-aware timestamp required')
    return t

def checked_hash(s): return isinstance(s,str) and bool(re.fullmatch('[0-9a-f]{64}',s))
def load_csv(data):
    r=csv.DictReader(io.StringIO(data.decode('utf-8'),newline=''))
    if not r.fieldnames or len(set(r.fieldnames))!=len(r.fieldnames): raise ValueError('Invalid CSV header')
    rows=list(r)
    if any(None in x or None in x.values() for x in rows): raise ValueError('Malformed CSV record')
    return rows

def num(v):
    if v in ('',None): return None
    x=float(v)
    if not math.isfinite(x): raise ValueError('Nonfinite number')
    return x

def contract(r):
    return tuple(r[k] for k in ('game_key','event_id','market','side','bet','tip_ct','matchup'))+(num(r['line']),num(r['odds']))

def ev(r):
    for k in ('ev','proxy_ev','conditional_ev'):
        v=num(r.get(k))
        if v is not None: return v
    return None

def validated_files(directory):
    d=Path(directory); rb=(d/'run_report.json').read_bytes(); r=json.loads(rb)
    if r.get('status') not in ('RESEARCH_REPLAY_NOT_CERTIFIED','AUDIT_ONLY_BLOCKED') or r.get('production_authority') is not False or r.get('wagering_authorized') is not False or r.get('verified_payloads')!=83: raise ValueError('Not a completed provisional V1 run')
    hashes=r['output_hashes']; names=set(hashes)
    if not REQUIRED<=names or not names<=REQUIRED|OPTIONAL: raise ValueError('Unexpected or missing output inventory')
    if not all(checked_hash(v) for v in r.get('input_hashes',{}).values()) or not {'history','reference','final_observations'}<=set(r.get('input_hashes',{})): raise ValueError('Missing or invalid input hashes')
    files={'run_report.json':rb}
    for name,h in hashes.items():
        b=(d/name).read_bytes()
        if sha(b)!=h: raise ValueError('Output hash mismatch: '+name)
        files[name]=b
    p=(d/'paste.txt').read_bytes()
    if sha(p)!=r['paste_sha256']: raise ValueError('Paste hash mismatch')
    files['paste.txt']=p
    if r.get('cutoff'): timestamp(r['cutoff'])
    if r.get('execution_mode')=='OPERATIONAL_PREFLIGHT_REQUIRED':
        pf=(d/'preflight.json').read_bytes(); raw=(d/'raw_paste.txt').read_bytes(); audit=json.loads(pf)
        if sha(pf)!=r['preflight_sha256'] or audit!=r['preflight'] or sha(raw)!=audit['raw_paste_sha256'] or sha(p)!=audit['normalized_paste_sha256']: raise ValueError('Preflight or raw paste mismatch')
        if audit['cutoff']!=r['cutoff'] or timestamp(audit['paste_received'])>timestamp(r['cutoff']): raise ValueError('Preflight cutoff mismatch')
        files.update({'preflight.json':pf,'raw_paste.txt':raw})
    rows=load_csv(files['ledger.csv']); quotes=load_csv(files['pasted_odds.csv']); qkeys={contract(q) for q in quotes}; keys=set(); grouped={}
    if not quotes or len(qkeys)!=len(quotes) or len(quotes)!=r['contracts'] or len(rows)!=r['model_rows'] or len(rows)!=2*len(quotes): raise ValueError('Contract coverage mismatch')
    for row in rows:
        k=tuple(row[x] for x in ('game_key','market','side','role'))
        if k in keys or row['role'] not in ROLES or not row['model'] or row['authorization']!='NOT_CERTIFIED': raise ValueError('Invalid or duplicate model identity')
        keys.add(k); grouped.setdefault(contract(row),set()).add(row['role'])
        if row['status']=='BLOCKED_NO_SCORING' and ev(row) is not None: raise ValueError('Blocked record contains EV')
    if set(grouped)!=qkeys or any(v!=ROLES for v in grouped.values()): raise ValueError('Quote/model identity mismatch')
    blocked=sum(x['status']=='BLOCKED_NO_SCORING' for x in rows); positive=sum((ev(x) or 0)>0 for x in rows)
    if blocked!=r['blocked_rows'] or len(rows)-blocked!=r['scorer_rows'] or positive!=r['positive_records'] or (r['status']=='AUDIT_ONLY_BLOCKED')!=(blocked==len(rows)): raise ValueError('Run count mismatch')
    return files,r,rows

def run_id(files):
    return sha(canonical({k:sha(v) for k,v in files.items()}))

def prediction_rows(rows,rid):
    result=[]
    for row in rows:
        identity=[row[k] for k in ('game_key','market','side','role','model')]
        result.append(dict(prediction_id=sha(canonical([rid,identity])),run_id=rid,**row))
    return result

def csv_bytes(rows):
    s=io.StringIO(newline=''); w=csv.DictWriter(s,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows);return s.getvalue().encode()

def verify(directory):
    d=Path(directory); m=json.loads((d/'manifest.json').read_bytes())
    if m.get('schema')!=SCHEMA or m.get('run_id')!=d.name or m.get('prospective_certified') is not False or m.get('wagering_authorized') is not False: raise ValueError('Invalid archive manifest')
    expected=m['files']
    if {x.name for x in d.iterdir()}!=set(expected)|{'manifest.json'} or any(Path(k).name!=k or k in ('.','..') for k in expected): raise ValueError('Archive inventory mismatch')
    for k,h in expected.items():
        p=d/k
        if not p.is_file() or p.is_symlink() or sha(p.read_bytes())!=h: raise ValueError('Archive checksum mismatch: '+k)
    files,r,rows=validated_files(d)
    if run_id(files)!=m['run_id'] or csv_bytes(prediction_rows(rows,m['run_id']))!=(d/'predictions.csv').read_bytes(): raise ValueError('Archive identity mismatch')
    if (m['model_records'],m['contracts'],m['blocked_records'],m['positive_records'])!=(len(rows),r['contracts'],r['blocked_rows'],r['positive_records']): raise ValueError('Archive counts mismatch')
    return m

def register(directory,store,*,execution_started=None,execution_completed=None,authority_sha256=None,workflow_hashes=None):
    files,r,rows=validated_files(directory); rid=run_id(files); store=Path(store);store.mkdir(parents=True,exist_ok=True);target=store/rid
    if target.exists():
        m=verify(target)
        return {'status':'ALREADY_REGISTERED','run_id':rid,'model_records':m['model_records']}
    if (execution_started is None)!=(execution_completed is None): raise ValueError('Incomplete execution clock context')
    recorded=now()
    if execution_started is not None and not timestamp(execution_started)<=timestamp(execution_completed)<=timestamp(recorded): raise ValueError('Invalid execution clock ordering')
    if authority_sha256 is not None and not checked_hash(authority_sha256): raise ValueError('Invalid authority checksum')
    if workflow_hashes is not None and not all(checked_hash(x) for x in workflow_hashes.values()): raise ValueError('Invalid workflow checksum')
    payload=dict(files);payload['predictions.csv']=csv_bytes(prediction_rows(rows,rid))
    m=dict(schema=SCHEMA,run_id=rid,registered_utc=recorded,registration_kind='RETROSPECTIVE_IMPORT' if execution_started is None else 'RUNNER_EXECUTION_LOCAL_CLOCK_UNVERIFIED',execution_started_utc=execution_started,execution_completed_utc=execution_completed,authority_sha256=authority_sha256,workflow_hashes=workflow_hashes,run_cutoff=r.get('cutoff'),paste_received_context=r.get('preflight',{}).get('paste_received'),bookmaker_observation_certified=False,prospective_certified=False,wagering_authorized=False,production_authority=False,model_records=len(rows),contracts=r['contracts'],blocked_records=r['blocked_rows'],positive_records=r['positive_records'],files={k:sha(v) for k,v in payload.items()})
    stage=Path(tempfile.mkdtemp(prefix='.staging-',dir=store))
    try:
        for k,b in payload.items(): (stage/k).write_bytes(b)
        (stage/'manifest.json').write_bytes(canonical(m))
        try: stage.rename(target)
        except OSError:
            if not target.exists(): raise
            verify(target);return {'status':'ALREADY_REGISTERED','run_id':rid,'model_records':len(rows)}
        verify(target)
    finally:
        if stage.exists(): shutil.rmtree(stage)
    return {'status':'REGISTERED','run_id':rid,'model_records':len(rows)}

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='action',required=True)
    a=s.add_parser('register');a.add_argument('run',type=Path);a.add_argument('store',type=Path)
    a=s.add_parser('verify');a.add_argument('snapshot',type=Path)
    a=p.parse_args();print(json.dumps(register(a.run,a.store) if a.action=='register' else verify(a.snapshot),indent=2))
if __name__=='__main__':main()
