"""Fail-closed external nfelo admission; approved hashes are a caller trust boundary.
No signature/authenticity claim. Frozen V1 join still owns pricing and cutoff rules.
"""
import csv, hashlib, io, math, re
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path

TOL=2e-4 # frozen source rounding tolerance

def checked_csv(path, digest):
    data=Path(path).read_bytes()
    if not re.fullmatch(r'[0-9a-f]{64}',digest or '') or hashlib.sha256(data).hexdigest()!=digest:
        raise ValueError('UNAPPROVED_INPUT_HASH')
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'),newline='')))

def utc(x):
    t=datetime.fromisoformat(x.replace('Z','+00:00'))
    if t.tzinfo is None:raise ValueError('MISSING_OFFSET')
    return t

def number(x):
    v=Decimal(str(x))
    if not v.is_finite():raise ValueError('NONFINITE_NUMBER')
    return v

def line(x):
    return None if x in ('',None) else number(x)

def teams(k):
    s,w,a,h=k.split('_')
    if not (s.isdigit() and w.isdigit() and a!=h and a and h):raise ValueError('BAD_GAME_KEY')
    return a,h

def quote_identity(q):
    a,h=teams(q['game_key']);market=q['market'];side=q['side'];parts=q['bet'].split();l=line(q['line']);o=number(q['odds'])
    if side not in ('Away','Home') or market not in ('Spread','Moneyline'):raise ValueError('INVALID_SIDE_OR_MARKET')
    if abs(o)<100 or o!=o.to_integral_value():raise ValueError('INVALID_ODDS')
    if len(parts)!=2 or parts[0]!=(a if side=='Away' else h):raise ValueError('SELECTION_SIDE_MISMATCH')
    if market=='Moneyline':
        if parts[1]!='ML' or l is not None:raise ValueError('SELECTION_LINE_MISMATCH')
    elif l is None or l*2!=(l*2).to_integral_value() or number(parts[1])!=l:raise ValueError('SELECTION_LINE_MISMATCH')
    if not q.get('quote_observed_utc'):raise ValueError('MISSING_QUOTE_RECEIPT')
    return (q['game_key'],str(q['event_id']),market,side,l,o,q['tip_ct'],utc(q['quote_observed_utc']))

def forecast_check(f,commit):
    if not re.fullmatch(r'[0-9a-f]{40}',commit or '') or f.get('source_commit')!=commit:raise ValueError('UNAPPROVED_SOURCE_COMMIT')
    a,h=teams(f['game_key'])
    if f.get('away_team')!=a or f.get('home_team')!=h:raise ValueError('FORECAST_TEAM_MISMATCH')
    if f.get('cohort')!='PROSPECTIVE_CAPTURE' or f.get('home_score') not in ('',None) or f.get('away_score') not in ('',None):raise ValueError('NOT_PROSPECTIVE_FORECAST')
    if utc(f['forecast_observed_utc'])>=utc(f['start_utc']):raise ValueError('POST_KICKOFF_FORECAST')
    l=number(f['home_line_close'])
    if l*2!=(l*2).to_integral_value():raise ValueError('INVALID_HANDICAP_GRID')
    def p(x):
        v=float(x)
        if not math.isfinite(v) or not 0<=v<=1:raise ValueError('INVALID_PROBABILITY')
        return v
    p(f['nfelo_home_probability_close'])
    a,h=[[p(f['nfelo_'+side+'_'+outcome+'_prob_close']) for outcome in ('cover','push','loss')] for side in ('away','home')]
    if any(abs(sum(v)-1)>TOL for v in (a,h)):raise ValueError('INVALID_PROBABILITY_MASS')
    if l!=l.to_integral_value() and (a[1]!=0 or h[1]!=0):raise ValueError('HALF_POINT_PUSH_NONZERO')
    if max(abs(a[0]-h[2]),abs(a[1]-h[1]),abs(a[2]-h[0]))>TOL:raise ValueError('OPPOSITE_SIDE_INCOHERENT')

def admit(quotes,forecast_path,quote_evidence_path,*,forecast_sha256,quote_sha256,approved_commit):
    """Admit game-level forecasts only when all offered ML/spread sides pass.
    Expected digests and commit must come from separately reviewed evidence, not the files themselves.
    """
    fs=checked_csv(forecast_path,forecast_sha256);ev=checked_csv(quote_evidence_path,quote_sha256)
    evidence=set()
    for q in ev:
        if q['market'] in ('Spread','Moneyline') and q.get('model')=='CHAMPION':
            k=quote_identity(q)
            if k in evidence:raise ValueError('DUPLICATE_EVIDENCE_CONTRACT')
            evidence.add(k)
    fi={f['game_key']:f for f in fs}
    if len(fi)!=len(fs):raise ValueError('DUPLICATE_FORECAST_GAME')
    grouped=defaultdict(list)
    for q in quotes:
        if q['market'] in ('Spread','Moneyline') and q.get('model')=='CHAMPION':grouped[q['game_key']].append(q)
    allowed=[];reasons={}
    for k,qs in grouped.items():
        if k not in fi:reasons[k]='NO_MATCHING_FORECAST';continue
        try:
            forecast_check(fi[k],approved_commit)
            identities=[quote_identity(q) for q in qs]
            if len(identities)!=len(set(identities)) or len({(q['market'],q['side']) for q in qs})!=len(qs):raise ValueError('DUPLICATE_QUOTE_SIDE')
            if len({q['event_id'] for q in qs})!=1:raise ValueError('INCONSISTENT_EVENT_ID')
            for market in {q['market'] for q in qs}:
                pair=[q for q in qs if q['market']==market]
                if {q['side'] for q in pair}!={'Away','Home'}:raise ValueError('MISSING_OPPOSITE_QUOTE')
                if market=='Spread' and sum(line(q['line']) for q in pair)!=0:raise ValueError('NONMIRRORED_SPREAD')
            if not set(identities)<=evidence:raise ValueError('QUOTE_NOT_IN_APPROVED_RECEIPT_EVIDENCE')
            allowed.append(fi[k]);reasons[k]='ADMITTED_TO_FROZEN_JOIN'
        except (ValueError,KeyError,TypeError,ArithmeticError) as exc:reasons[k]=str(exc)
    return allowed,{'game_status':reasons,'counts':dict(Counter(reasons.values())),'approved_forecast_sha256':forecast_sha256,'approved_quote_sha256':quote_sha256,'approved_commit':approved_commit,'receipt_authenticity':'NOT_INDEPENDENTLY_AUTHENTICATED','production_authority':False}
