"""Read-only adapter for V1's standalone normalized quotes and replay ledger.

Never grant registry authority: V1 is an archived-research scoring contract.
The caller runs the checksum-pinned standalone runner before invoking this adapter.
"""
from __future__ import annotations
import csv
import math
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from gambling.core.quotes import QuoteSide, SIDES
from gambling.models.base import (ScoreRow, binary_probability_row, EVALUATED,
    NOT_EVALUATED_BY_MODEL, QUALIFIED, RESEARCH_POSITIVE_EV, PASS)
from gambling.scoring.sheet import assemble

RELEASES = {'CHAMPION':'NFL_REV2_CAL_20261024','CHALLENGER':'NFL_W8_FULL_SLOPE_20261026'}
ACTIONS = {'PRODUCTION_QUALIFIED':QUALIFIED,'RESEARCH_POSITIVE_EV':RESEARCH_POSITIVE_EV,'PASS':PASS}

def number(x):
    if x in ('', None): return None
    v = float(x)
    if not math.isfinite(v): raise ValueError('Nonfinite number')
    return v

def read(path):
    with Path(path).open(newline='', encoding='utf-8') as f: return list(csv.DictReader(f))

def timestamp(s):
    if not s or s == 'NOT_PUBLISHED_BY_SOURCE': return ''
    d = datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('Naive timestamp')
    return d.astimezone(timezone.utc).isoformat()

def key(r):
    return (r['event_id'],r['market'],r['bet'],number(r['line']),number(r['odds']))

def adapt(quote_rows, ledger):
    quotes=[]; index={}; seen=set(); events={}
    for r in quote_rows:
        if r['model']!='CHAMPION': continue
        k=key(r); market=r['market']; side=r['side']; eid=r['event_id']
        if k in index or (eid,market,side) in seen: raise ValueError('Duplicate quote')
        if market not in SIDES or side not in SIDES[market] or r.get('bookmaker','Bovada' if r.get('source_url','').startswith('https://www.bovada.lv/') else '')!='Bovada': raise ValueError('Invalid quote identity')
        if k[-1] is None or abs(k[-1])<100: raise ValueError('Invalid price')
        if (market=='Moneyline') != (k[-2] is None): raise ValueError('Invalid line')
        away,home=r['matchup'].split(' @ ')
        start=datetime.strptime(r['tip_ct'],'%Y-%m-%d %H:%M CT').replace(tzinfo=ZoneInfo('America/Chicago')).astimezone(timezone.utc).isoformat()
        effective=timestamp(r.get('book_quote_utc')); observed=timestamp(r.get('quote_observed_utc'))
        if any(t and t>=start for t in (effective,observed)): raise ValueError('Post-start quote')
        identity=(away,home,start)
        if eid in events and events[eid]!=identity: raise ValueError('Conflicting event identity')
        events[eid]=identity; seen.add((eid,market,side))
        q=QuoteSide('NFL',eid,start,away,home,market,side,away if side=='Away' else home if side=='Home' else side,k[-2],k[-1],f'V1:{eid}:{market}:{side}',effective,'OFFERED_PREGAME','Bovada',r.get('source_url',''))
        quotes.append(q); index[k]=(q,r,observed)
    if not quotes or any((eid,m,s) not in seen for eid in events for m,ss in SIDES.items() for s in ss): raise ValueError('Incomplete board')
    scores=[]; source={}
    for r in ledger:
        k=key(r); role=r['role']; rid=RELEASES[role]
        if k not in index or r['authorization']!='NOT_CERTIFIED' or r.get('sizing_authorization')!='NOT_CERTIFIED': raise ValueError('Unmatched or authorized ledger row')
        q,raw,observed=index[k]; sk=(rid,q.quote_id)
        if sk in source or r['matchup']!=raw['matchup'] or r['tip_ct']!=raw['tip_ct']: raise ValueError('Duplicate or conflicting ledger row')
        p=number(r['conditional_p']); pp=number(r['p_push']); status=r['status']; action=r['source_action']; tier=r['tier'] or None
        if number(r['adjusted_kelly']) is not None: raise ValueError('Unexpected adjusted allocation')
        common=dict(recorded_role=role,adjusted_kelly_null_reason=r['adjusted_kelly_status'])
        if status=='NO_ORIGINAL_RULE_RECORD':
            if p is not None or tier or action: raise ValueError('Inconsistent absent rule')
            s=ScoreRow(rid,q.quote_id,NOT_EVALUATED_BY_MODEL,reason=status,**common)
        else:
            common.update(original_tier=tier,model_signal=r['segment'] or None,model_action=action,action_class=ACTIONS[action],legacy_ev=number(r['conditional_ev']),legacy_full_kelly=number(r['full_kelly']))
            if status=='RULE_WITHOUT_CALIBRATED_PROBABILITY' and p is None:
                s=ScoreRow(rid,q.quote_id,EVALUATED,reason=status,**common)
            elif status in ('HALF_POINT_EV_REPRODUCED','CONDITIONAL_EV_ONLY_PUSH_UNAVAILABLE') and p is not None:
                no_push=q.market!='Moneyline' and q.line is not None and q.line%1==0.5
                if (status=='HALF_POINT_EV_REPRODUCED')!=no_push or (pp==0)!=no_push: raise ValueError('Invalid push basis')
                s=binary_probability_row(release_id=rid,quote_id=q.quote_id,p_win=p,push_possible=not no_push,**common)
            else: raise ValueError('Inconsistent probability status')
        scores.append(s);source[sk]=(r,raw,observed)
    if set(source)!={(rid,q.quote_id) for q in quotes for rid in RELEASES.values()}: raise ValueError('Incomplete ledger')
    out=assemble(quotes,scores,authority=None,releases=list(RELEASES.values()))
    for row in out:
        r,raw,observed=source[row['model_release_id'],row['quote_id']]
        for field,expected in [('ev',r['conditional_ev']),('full_kelly',r['full_kelly'])]:
            a,b=row[field],number(expected)
            if (a is None)!=(b is None) or (a is not None and abs(a-b)>1e-12): raise ValueError('Pricing parity failure: '+field)
        row.update(release_wager_authorized=False,release_scoring_authority=False,
                   nfl_quote_observed_utc=observed or None,nfl_quote_timestamp_basis=raw.get('quote_timestamp_basis') or None,
                   nfl_source_url=raw.get('source_url') or None,nfl_game_key=raw['game_key'],nfl_price_id=raw.get('price_id') or None)
        # Preserve V1 source data without substituting proxy/diagnostic probabilities into shared EV.
        row.update({'nfl_v1_'+k:v for k,v in r.items()})
        if row['status']=='PRODUCTION_QUALIFIED': raise ValueError('Unexpected production authority')
    return out

def build_authority_v1_sheet(quotes_csv, ledger_csv):
    return adapt(read(quotes_csv),read(ledger_csv))
