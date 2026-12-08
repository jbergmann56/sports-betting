"""Explicit wager attribution audit. No betting actions, model fitting or database writes.
Operator supplied links and local clocks are not independently authenticated evidence.
"""
import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo
from datetime import datetime
try:
    from .scoring_archive import verify, load_csv, sha, timestamp, checked_hash
except ImportError:
    from scoring_archive import verify, load_csv, sha, timestamp, checked_hash

CT = ZoneInfo('America/Chicago')
CENT = Decimal('.01')
IDENTITY = ('game_key','market','side','bet')
WAGER_FIELDS = ('ticket_id','game_key','market','side','bet','line','odds','placed_utc','currency','stake','settlement','settled_utc','net_pnl')
LINK_FIELDS = ('ticket_id','run_id','prediction_id','decision_utc','evidence_ref')
SUMMARY_FIELDS = ('model','role','market','tier','segment','linked_tickets','settled_tickets','stake_usd','cash_pnl_usd','cash_pnl_per_bet_usd')


def decimal(s):
    x = Decimal(str(s))
    if not x.is_finite(): raise ValueError('Nonfinite number')
    return x


def money(s):
    x = decimal(s)
    if x != x.quantize(CENT): raise ValueError('Sub-cent amount')
    return x


def line(s): return None if s == '' else decimal(s)


def odds(s):
    x = decimal(s)
    if abs(x)<100 or x != x.to_integral_value(): raise ValueError('Invalid American odds')
    return x


def indexed(rows, required):
    result = {}
    for r in rows:
        if not set(required)<=set(r): raise ValueError('Missing required fields')
        k=r['ticket_id']
        if not k or k.strip()!=k or k in result: raise ValueError('Duplicate or invalid ticket identity')
        result[k]=r
    return result


def wager_values(w):
    if w['currency']!='USD': raise ValueError('Unsupported currency')
    stake=money(w['stake']); o=odds(w['odds']); placed=timestamp(w['placed_utc'])
    if stake<=0: raise ValueError('Nonpositive stake')
    state=w['settlement']
    if state=='OPEN':
        if w['settled_utc'] or w['net_pnl']: raise ValueError('Open wager has settlement')
        return stake,None,placed
    if state not in ('WIN','LOSS','PUSH','VOID'): raise ValueError('Unsupported settlement')
    if timestamp(w['settled_utc'])<placed: raise ValueError('Settlement precedes placement')
    pnl=money(w['net_pnl'])
    expected={'WIN':stake*(o/100 if o>0 else 100/-o),'LOSS':-stake,'PUSH':Decimal(0),'VOID':Decimal(0)}[state]
    if pnl!=expected.quantize(CENT,rounding=ROUND_HALF_UP): raise ValueError('Settlement P&L mismatch')
    return stake,pnl,placed


def audit(wagers,links,store):
    wi=indexed(wagers,WAGER_FIELDS); li=indexed(links,LINK_FIELDS)
    if set(li)-set(wi): raise ValueError('Link references unknown ticket')
    cache={}; out=[]; groups=defaultdict(list)
    for tid,w in sorted(wi.items()):
        l=li.get(tid); row=dict(w,attribution_status='UNLINKED',reason='No explicit prediction link',run_id='',prediction_id='',model='',role='',tier='',segment='',decision_utc='',evidence_ref='')
        stake,pnl,placed=wager_values(w)
        if l:
            row.update({k:l[k] for k in LINK_FIELDS if k!='ticket_id'})
            try:
                rid,pid=l['run_id'],l['prediction_id']
                if not checked_hash(rid) or not checked_hash(pid): raise ValueError('Invalid archive identifier')
                if not l['evidence_ref'].strip(): raise ValueError('Missing explicit evidence reference')
                if rid not in cache:
                    p=Path(store)/rid; m=verify(p)
                    rr=json.loads((p/'run_report.json').read_bytes())
                    ps=load_csv((p/'predictions.csv').read_bytes()); cache[rid]=(m,rr,{x['prediction_id']:x for x in ps})
                m,rr,ps=cache[rid]
                if pid not in ps: raise ValueError('Prediction not found in specified run')
                p=ps[pid]
                if any(w[k]!=p[k] for k in IDENTITY) or line(w['line'])!=line(p['line']) or odds(w['odds'])!=odds(p['odds']): raise ValueError('Exact contract mismatch')
                if p['status']=='BLOCKED_NO_SCORING': raise ValueError('Blocked prediction')
                if not p.get('tier') or not p.get('segment'): raise ValueError('Missing model tier or segment')
                if m['registration_kind']!='RUNNER_EXECUTION_LOCAL_CLOCK_UNVERIFIED' or rr.get('execution_mode')!='OPERATIONAL_PREFLIGHT_REQUIRED': raise ValueError('Retrospective or archived replay')
                if not all(m.get(k) for k in ('execution_started_utc','execution_completed_utc','registered_utc','run_cutoff','paste_received_context')): raise ValueError('Missing execution chronology')
                started,completed,registered,cutoff,received=(timestamp(m[k]) for k in ('execution_started_utc','execution_completed_utc','registered_utc','run_cutoff','paste_received_context'))
                decision=timestamp(l['decision_utc']); tip=datetime.strptime(p['tip_ct'],'%Y-%m-%d %H:%M CT').replace(tzinfo=CT)
                if not received<=cutoff<=completed<=registered<=decision<=placed<tip or not started<=completed: raise ValueError('Pre-wager chronology not supported')
                row.update(model=p['model'],role=p['role'],tier=p['tier'],segment=p['segment'],attribution_status='EXPLICIT_LINK_LOCAL_CLOCK_UNVERIFIED',reason='Operator supplied link; not independently authenticated')
                groups[tuple(row[k] for k in SUMMARY_FIELDS[:5])].append((stake,pnl))
            except (ValueError,KeyError,OSError,InvalidOperation,TypeError) as exc:
                row.update(attribution_status='REJECTED_LINK',reason=str(exc))
        out.append(row)
    summary=[]
    for key,vals in sorted(groups.items()):
        settled=[(s,p) for s,p in vals if p is not None]; n=len(settled)
        total=sum((p for _,p in settled),Decimal(0)); stake=sum((s for s,_ in settled),Decimal(0))
        summary.append(dict(zip(SUMMARY_FIELDS,[*key,len(vals),n,str(stake),str(total) if n else None,str((total/n).quantize(CENT,rounding=ROUND_HALF_UP)) if n else None])))
    return out,summary,dict(scope='OPERATOR_EXPLICIT_LINK_AUDIT_ONLY',tickets=len(wi),counts=dict(Counter(x['attribution_status'] for x in out)),independently_certified_attribution=False,production_authority=False,wagering_authorized=False,auto_cash_pnl_update=False)


def csv_out(rows,fields):
    s=io.StringIO(newline=''); w=csv.DictWriter(s,fieldnames=fields); w.writeheader(); w.writerows(rows); return s.getvalue().encode()


def export(wagers,links,store,output):
    wb=Path(wagers).read_bytes(); lb=Path(links).read_bytes()
    rows,summary,report=audit(load_csv(wb),load_csv(lb),store)
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    fields=list(dict.fromkeys(k for r in rows for k in r)) or list(WAGER_FIELDS)+['attribution_status','reason']+list(LINK_FIELDS[1:])+['model','role','tier','segment']
    payload={'ticket_audit.csv':csv_out(rows,fields),'operator_linked_cash_summary.csv':csv_out(summary,SUMMARY_FIELDS)}
    for n,b in payload.items(): (output/n).write_bytes(b)
    report.update(input_hashes={'wagers':sha(wb),'links':sha(lb)},output_hashes={n:sha(b) for n,b in payload.items()})
    (output/'attribution_report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('wagers','links','store','output'): p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();print(json.dumps(export(a.wagers,a.links,a.store,a.output),indent=2))
