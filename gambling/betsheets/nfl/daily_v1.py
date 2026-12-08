"""Timestamp-ordered NFL replay comparison and opt-in consolidated export."""
from __future__ import annotations
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path


def stamp(value):
    d=datetime.fromisoformat(value.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('Timestamp missing offset')
    return d


def key(r):
    return (r['sport'],r['nfl_game_key'] or 'UNMATCHED:'+r['event_id'],r['market'],r['side'],r['model_release_id'])


def positive(r):
    return r['model_status'] in ('SCORED','CONDITIONAL_SCORED') and bool(r['ev']) and Decimal(r['ev'])>0


def read_run(directory):
    root=Path(directory); report=json.loads((root/'run_report.json').read_text())
    mode=report['status']
    if mode not in ('EXTERNAL_REPLAY_NOT_CERTIFIED','BLOCKED_NO_SCORING') or report['production_authority'] is not False or report['wagering_authorized'] is not False:
        raise ValueError('Unsupported run status or authority')
    name='blocked_sheet.csv' if mode=='BLOCKED_NO_SCORING' else 'shared_sheet.csv'
    path=root/name; data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=report['sheet_sha256']: raise ValueError('Run sheet checksum mismatch')
    with path.open(newline='',encoding='utf-8') as f:
        reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
    if not rows or len(rows)!=report['model_rows'] or len({key(r) for r in rows})!=len(rows): raise ValueError('Invalid stable-key coverage')
    cutoff=stamp(report['cutoff_utc']);observations=[]
    for r in rows:
        if r['sport']!='NFL' or r['release_wager_authorized']!='False' or r['status']=='PRODUCTION_QUALIFIED':raise ValueError('Unexpected sport or authorization')
        observed=stamp(r['nfl_quote_observed_utc']);observations.append(observed)
        if mode!='BLOCKED_NO_SCORING' and (observed>cutoff or (r['model_status']!='BLOCKED' and cutoff>=stamp(r['start_time_utc']))):raise ValueError('Invalid scored chronology')
    return report,fields,rows,min(observations),max(observations)


def compare(current,previous=None):
    cr,fields,rows,cmin,cmax=read_run(current); prior={}; removed=[]
    audit=cr['status']=='BLOCKED_NO_SCORING'; pr=None
    if previous is not None and not audit:
        pr,_,prows,pmin,pmax=read_run(previous)
        if pr['status']!='EXTERNAL_REPLAY_NOT_CERTIFIED':raise ValueError('Previous run is audit-only')
        if any(cr[k]!=pr[k] for k in ('season','week','archive_sha256')):raise ValueError('Different replay scope')
        for field in ('history','reference'):
            if cr['external_input_hashes'][field]!=pr['external_input_hashes'][field]:raise ValueError('Different feature/reference inputs')
        if stamp(pr['cutoff_utc'])>=stamp(cr['cutoff_utc']) or pmax>=cmin or stamp(pr['cutoff_utc'])>=cmin:raise ValueError('Previous capture is not strictly earlier')
        prior={key(r):r for r in prows}
        removed=[r for r in prows if key(r) not in {key(x) for x in rows}]
    changes=Counter();signals=Counter();flags_count=Counter()
    extra=['nfl_previous_quote_id','nfl_previous_observed_utc','nfl_comparison_flags','nfl_signal_change']
    for r in rows:
        p=prior.get(key(r));flags=[];signal='NOT_COMPARED'
        if audit:state='NO_PREVIOUS_SHEET';flags=['AUDIT_ONLY']
        elif pr is None:state='NO_PREVIOUS_SHEET';flags=['NO_PREVIOUS_SHEET']
        elif not r['nfl_game_key']:state='NO_PREVIOUS_SHEET';flags=['UNMATCHED_GAME_IDENTITY']
        elif p is None:state='NEW';flags=['NEW_TO_CAPTURE'];signal='POSITIVE_NEWLY_CAPTURED' if positive(r) else 'NOT_PREVIOUSLY_CAPTURED'
        else:
            if any(r[k]!=p[k] for k in ('event_id','away','home','bookmaker','selection')):raise ValueError('Stable game identity conflict')
            for field,label in [('line','LINE_CHANGED'),('american_odds','PRICE_CHANGED')]:
                a,b=r[field],p[field]
                if (Decimal(a) if a else None)!=(Decimal(b) if b else None):flags.append(label)
            if any(r[k]!=p[k] for k in ('status','model_status','original_tier','model_signal','model_action','quote_status')):flags.append('STATUS_CHANGED')
            if r['start_time_utc']!=p['start_time_utc']:flags.append('KICKOFF_CHANGED')
            if not flags:flags=['UNCHANGED']
            state=next((f for f in ('LINE_CHANGED','PRICE_CHANGED','STATUS_CHANGED') if f in flags),'STATUS_CHANGED' if 'KICKOFF_CHANGED' in flags else 'UNCHANGED')
            if r['model_status']=='BLOCKED' or p['model_status']=='BLOCKED':signal='BLOCKED_COMPARISON'
            elif positive(r) and positive(p):signal='POSITIVE_RETAINED'
            elif positive(r):signal='POSITIVE_NOW' if p['ev'] else 'POSITIVE_NOW_PRIOR_EV_UNKNOWN'
            elif positive(p):signal='POSITIVE_LOST' if r['ev'] else 'PRIOR_POSITIVE_CURRENT_EV_UNKNOWN'
            else:signal='NO_POSITIVE_SIGNAL'
        r.update(new_vs_previous=state,nfl_previous_quote_id=p['quote_id'] if p else '',nfl_previous_observed_utc=p['nfl_quote_observed_utc'] if p else '',nfl_comparison_flags=';'.join(flags),nfl_signal_change=signal)
        changes[state]+=1;signals[signal]+=1;flags_count.update(flags)
    return fields+extra,rows,removed,dict(mode='AUDIT_ONLY' if audit else 'RESEARCH_REPLAY',current_sheet_sha256=cr['sheet_sha256'],previous_sheet_sha256=pr['sheet_sha256'] if pr else None,model_rows=len(rows),matched_previous_rows=sum(bool(r['nfl_previous_quote_id']) for r in rows),previous_only_rows=len(removed),changes=dict(changes),flags=dict(flags_count),signals=dict(signals),production_authority=False,wagering_authorized=False)


def export_run(current,output,previous=None):
    from gambling.betsheets.extended_export import export
    fields,rows,removed,report=compare(current,previous)
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    name='blocked_sheet.csv' if report['mode']=='AUDIT_ONLY' else 'shared_sheet.csv'
    def write(name,cols,data):
        with (output/name).open('x',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(data)
    write(name,fields,rows)
    if removed:write('previous_only.csv',list(removed[0]),removed)
    report['export']=export([output/name],output/'consolidated')
    (output/'comparison_report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report


def run_daily_v1(archive,capture,history,reference,season,week,cutoff,output,*,previous=None,**kwargs):
    from gambling.betsheets.nfl.external_v1 import run_external_v1
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    report=run_external_v1(archive,capture,history,reference,season,week,cutoff,output/'scoring',**kwargs)
    presentation=export_run(output/'scoring',output/'presentation',previous)
    return {'scoring':report,'presentation':presentation}
