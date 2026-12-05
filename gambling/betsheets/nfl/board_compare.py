"""Compare completed manual NFL runs, not authenticated live quote observations."""
import csv, hashlib, json, math
from collections import Counter
from datetime import datetime
from pathlib import Path

SCHEMA='NFL_MANUAL_BOARD_COMPARISON_V1'
ROLES={'CHAMPION','CHALLENGER'}
CONTEXT=('history','reference','final_observations')

def sha(data): return hashlib.sha256(data).hexdigest()
def number(v):
    if v in ('',None): return None
    v=float(v)
    if not math.isfinite(v): raise ValueError('Nonfinite numeric field')
    return v

def timestamp(s):
    if not s: raise ValueError('Missing run cutoff')
    t=datetime.fromisoformat(s.replace('Z','+00:00'))
    if t.tzinfo is None: raise ValueError('Naive cutoff')
    return t

def identity(r): return tuple(r[k] for k in ('game_key','market','side','role'))
def index(rows,frozen):
    idx={identity(r):r for r in rows}
    if len(idx)!=len(rows): raise ValueError('Duplicate stable model-side key')
    for g in frozen.groups(rows):
        c,h=g['CHAMPION'],g['CHALLENGER']
        if any(c[k]!=h[k] for k in ('game_key','side','week')): raise ValueError('Opposing model identity mismatch')
    for r in rows:
        if not r['game_key'] or r['role'] not in ROLES or r['side'] not in {'Away','Home','Over','Under'}: raise ValueError('Invalid row identity')
        if (r['market']=='Total') != (r['side'] in {'Over','Under'}) or r['market'] not in {'Spread','Moneyline','Total'}: raise ValueError('Invalid market side')
        if r['status']=='BLOCKED_NO_SCORING' and frozen.ev(r)[0] is not None: raise ValueError('Blocked row contains EV')
    return idx

def read_run(directory,frozen):
    p=Path(directory); rb=(p/'run_report.json').read_bytes(); report=json.loads(rb); data=(p/'ledger.csv').read_bytes()
    if report.get('status') not in ('RESEARCH_REPLAY_NOT_CERTIFIED','AUDIT_ONLY_BLOCKED') or report.get('production_authority') is not False or report.get('wagering_authorized') is not False or report.get('verified_payloads')!=83: raise ValueError('Not a completed provisional V1 run')
    if sha(data)!=report.get('output_hashes',{}).get('ledger.csv'): raise ValueError('Ledger hash mismatch')
    import io
    rows=list(csv.DictReader(io.StringIO(data.decode('utf-8'),newline='')))
    if len(rows)!=report.get('model_rows') or len(rows)!=2*report.get('contracts',-1): raise ValueError('Ledger coverage mismatch')
    if sum(r['status']=='BLOCKED_NO_SCORING' for r in rows)!=report.get('blocked_rows'): raise ValueError('Blocked coverage mismatch')
    if sum((frozen.ev(r)[0] or 0)>0 for r in rows)!=report.get('positive_records'): raise ValueError('Positive coverage mismatch')
    index(rows,frozen);timestamp(report.get('cutoff'))
    return rows,report,{'ledger_sha256':sha(data),'report_sha256':sha(rb)}

def compare(previous,current,pr,cr,frozen):
    if timestamp(pr.get('cutoff'))>=timestamp(cr.get('cutoff')): raise ValueError('Previous run cutoff is not strictly earlier')
    pi,ci=index(previous,frozen),index(current,frozen)
    inputs_known=all(pr.get('input_hashes',{}).get(k) and cr.get('input_hashes',{}).get(k) for k in CONTEXT)
    same_inputs=inputs_known and all(pr['input_hashes'][k]==cr['input_hashes'][k] for k in CONTEXT)
    result=[]
    for k in sorted(pi.keys()|ci.keys()):
        p,c=pi.get(k),ci.get(k); x=c or p
        pv,pb=frozen.ev(p) if p else (None,'UNAVAILABLE'); cv,cb=frozen.ev(c) if c else (None,'UNAVAILABLE')
        pl,cl=number(p['line']) if p else None,number(c['line']) if c else None
        po,co=number(p['odds']) if p else None,number(c['odds']) if c else None
        flags=[]; delta=None
        if p is None: quote='CURRENT_ONLY'; state='NOT_ON_PREVIOUS_BOARD'
        elif c is None: quote='PREVIOUS_ONLY'; state='NOT_ON_CURRENT_BOARD'
        else:
            if pl!=cl: flags.append('LINE_CHANGED')
            if po!=co: flags.append('PRICE_CHANGED')
            if p.get('quote_status')!=c.get('quote_status'): flags.append('QUOTE_STATUS_CHANGED')
            quote=';'.join(flags) or 'UNCHANGED'
            if any(p[f]!=c[f] for f in ('event_id','matchup','tip_ct','week')): state='EVENT_METADATA_CHANGED'
            elif p['model']!=c['model']: state='MODEL_RELEASE_CHANGED'
            elif p['status']=='BLOCKED_NO_SCORING' or c['status']=='BLOCKED_NO_SCORING': state='BLOCKED_IN_ONE_OR_BOTH'
            elif pl!=cl or p['bet']!=c['bet']: state='DIFFERENT_HANDICAP_OR_SELECTION'
            elif not inputs_known: state='FEATURE_INPUTS_UNVERIFIED'
            elif not same_inputs: state='FEATURE_INPUTS_CHANGED'
            elif pv is None or cv is None: state='EV_UNAVAILABLE_IN_ONE_OR_BOTH'
            elif pb!=cb: state='EV_BASIS_CHANGED'
            else:
                delta=cv-pv
                state=('NEW_POSITIVE_SNAPSHOT' if pv<=0<cv else 'NO_LONGER_POSITIVE_SNAPSHOT' if cv<=0<pv else 'POSITIVE_IN_BOTH' if pv>0 and cv>0 else 'NONPOSITIVE_IN_BOTH')
        result.append(dict(game_key=k[0],market=k[1],side=k[2],role=k[3],tip_ct=x['tip_ct'],previous_bet=p['bet'] if p else None,current_bet=c['bet'] if c else None,previous_line=pl,current_line=cl,previous_odds=po,current_odds=co,quote_change=quote,previous_ev=pv,current_ev=cv,previous_ev_basis=pb,current_ev_basis=cb,ev_delta=delta,previous_positive=pv>0 if pv is not None else None,current_positive=cv>0 if cv is not None else None,signal_comparison=state,previous_status=p['status'] if p else None,current_status=c['status'] if c else None,previous_blockers=p.get('input_blockers') if p else None,current_blockers=c.get('input_blockers') if c else None))
    result.sort(key=lambda r:(r['tip_ct'],r['game_key'],r['market'],r['side'],r['role']))
    return result,dict(schema=SCHEMA,scope='DESCRIPTIVE_RUN_SNAPSHOTS_ONLY',previous_cutoff=pr['cutoff'],current_cutoff=cr['cutoff'],same_feature_input_hashes=bool(same_inputs),previous_rows=len(pi),current_rows=len(ci),matched_rows=len(pi.keys()&ci.keys()),union_rows=len(result),quote_counts=dict(Counter(r['quote_change'] for r in result)),signal_counts=dict(Counter(r['signal_comparison'] for r in result)),time_certified_signal_changes=False,bookmaker_observation_order_verified=False,production_authority=False,wagering_authorized=False)

def export(previous_dir,current_rows,current_report,frozen,out):
    previous,pr,source=read_run(previous_dir,frozen)
    rows,report=compare(previous,current_rows,pr,current_report,frozen)
    report['previous_source']=source
    report['current_ledger_sha256']=current_report['output_hashes']['ledger.csv']
    out=Path(out)
    with (out/'board_comparison.csv').open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    report['comparison_csv_sha256']=sha((out/'board_comparison.csv').read_bytes())
    with (out/'board_comparison.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2,allow_nan=False);f.write('\n')
    return report
