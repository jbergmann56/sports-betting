"""Fail-closed eligibility and strict positive-EV delta classification for NFL research scores.

Does not retrieve odds, assume result finality, or authorize betting.
Usage: python operational_gate.py --current integrated.csv --out audited.csv --asof 2026-11-22T16:42:00-06:00 [--previous PREV_SCORES.csv] [--status STATUS.csv]
"""
import argparse,csv,datetime as dt,hashlib
from pathlib import Path
from zoneinfo import ZoneInfo
CT=ZoneInfo('America/Chicago')

def read(p):
    with open(p, newline='',encoding='utf-8-sig') as f: return list(csv.DictReader(f))

def utc_time(s):
    if not s or s.strip().upper() in ('NOT_PUBLISHED_BY_SOURCE','UNKNOWN','NA','N/A'): return None
    try: value=dt.datetime.fromisoformat(s.strip().replace('Z','+00:00'))
    except ValueError: raise ValueError('Invalid timestamp: '+s)
    if value.tzinfo is None or value.utcoffset() is None: raise ValueError('Timezone required for timestamp: '+s)
    return value.astimezone(dt.timezone.utc)

def kickoff(s):
    try: return dt.datetime.strptime(s.strip(),'%Y-%m-%d %H:%M CT').replace(tzinfo=CT).astimezone(dt.timezone.utc)
    except ValueError: raise ValueError('Invalid kickoff CT: '+s)

def event_states(p):
    if not p: return {}
    states={}
    for r in read(p):
        k=r['game_key']; state=r['status'].strip().lower()
        if k in states or state not in ('scheduled','inprogress','final','cancelled','postponed'):
            raise ValueError('Duplicate/invalid game status for '+k)
        states[k]=state
    return states

def valuation_key(r): return (r.get('bookmaker',''),r['game_key'],r['market'],r['side'],r['model_version'])

def compare_valuations(r,p):
    if p is None:return 'NO_PRIOR_SCORED_SNAPSHOT',''
    if r.get('forecast_asof')!=p.get('forecast_asof') or r.get('probability_status')!=p.get('probability_status'):
        return 'MODEL_BASIS_CHANGED',''
    # No comparing mathematically equal-model outputs when the older input has no documented as-of information.
    if not r.get('forecast_asof') or not p.get('forecast_asof'):return 'ASOF_NOT_COMPARABLE',''
    if not r.get('forecast_signature') or not p.get('forecast_signature') or r['forecast_signature'] != p['forecast_signature']:
        return 'FORECAST_CHANGED_OR_UNVERIFIED',''
    if r.get('quote_time_utc','').upper() in ('','NOT_PUBLISHED_BY_SOURCE') or p.get('quote_time_utc','').upper() in ('','NOT_PUBLISHED_BY_SOURCE'):
        return 'MISSING_QUOTE_PROVENANCE',''
    old=float(p['ev']);new=float(r['ev']); delta=new-old
    if new>0 and old<=0: label='NEW_POSITIVE_EV'
    elif new>0 and old>0:label='POSITIVE_IMPROVED' if delta>1e-10 else 'POSITIVE_REDUCED' if delta<-1e-10 else 'POSITIVE_UNCHANGED'
    elif old>0 and new<=0:label='POSITIVE_REMOVED'
    else:label='NONPOSITIVE'
    return label,delta

def audit(current,output,asof,previous=None,status=None):
    at=utc_time(asof)
    if at is None:raise ValueError('Current as-of timestamp required')
    states=event_states(status)
    curr=read(current)
    if not curr:raise ValueError('Empty current score ledger')
    earlier={valuation_key(r):r for r in read(previous)} if previous else {}
    if previous and len(earlier)!=len(read(previous)): raise ValueError('Duplicate prior model/market valuation')
    observed=set();out=[]
    for r in curr:
        k=valuation_key(r)
        if k in observed:raise ValueError('Duplicate current model/market valuation '+str(k))
        observed.add(k)
        kick=kickoff(r['kickoff_ct'])
        quote=utc_time(r.get('quote_time_utc') or '')
        source_state=states.get(r['game_key'])
        causes=[]
        if quote is None: causes.append('QUOTE_TIMESTAMP_UNVERIFIED')
        elif quote>=kick:causes.append('QUOTE_NOT_PREGAME')
        elif quote>at:causes.append('QUOTE_TIMESTAMP_IN_FUTURE')
        if kick<=at:causes.append('GAME_ALREADY_STARTED_BY_ASOF')
        if source_state in ('inprogress','final','cancelled','postponed'):causes.append('EVENT_STATE_'+source_state.upper())
        if source_state is None:causes.append('EVENT_STATUS_UNVERIFIED')
        if r.get('bet_authorized','').lower() in ('true','1','yes'):raise ValueError('Research rows cannot be authorized')
        # Keep model probability math visible; this gate is eligibility and governance, not forecasting.
        outcome='PRE_GAME_VERIFIED_RESEARCH_ONLY' if not causes else 'BLOCKED_'+'__'.join(causes)
        delta_label,delta=compare_valuations(r,earlier.get(k))
        row=dict(r)
        row.update(asof_utc=at.isoformat(),kickoff_utc=kick.isoformat(),eligibility_status=outcome,
                   event_status=source_state or 'UNVERIFIED',ev_delta_class=delta_label,ev_delta=delta,
                   distinct_price_or_handicap=r.get('contract_change',''),
                   selection_authorization='RESEARCH_ONLY_NO_STAKES',
                   snapshot_input_sha256=hashlib.sha256(Path(current).read_bytes()).hexdigest())
        out.append(row)
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=out[0].keys());writer.writeheader();writer.writerows(out)
    from collections import Counter
    return {'model_rows':len(out),'games':len({r['game_key'] for r in out}),
            'eligibility':dict(Counter('VERIFIED_RESEARCH' if r['eligibility_status']=='PRE_GAME_VERIFIED_RESEARCH_ONLY' else 'BLOCKED' for r in out)),
            'positive_ev_rows':sum(float(r['ev'])>0 for r in out),
            'true_new_positive_proven':sum(r['ev_delta_class']=='NEW_POSITIVE_EV' for r in out)}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--current',required=True);ap.add_argument('--out',required=True);ap.add_argument('--asof',required=True);ap.add_argument('--previous');ap.add_argument('--status')
    a=ap.parse_args();print(audit(a.current,a.out,a.asof,a.previous,a.status))
