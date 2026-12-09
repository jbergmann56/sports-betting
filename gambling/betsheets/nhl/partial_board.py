"""Explicit partial-slate intake: score complete games, preserve blocked quote slots."""
import datetime as dt
import re
from . import pasted_board as pb

MODELS = ('Day-0 Champion', 'Week 8 Structural', 'V15 Conditional Count')
GS_MODELS = {'GS ML':'GS Moneyline Day-0 V1', 'GS Spread':'GS Spread Day-0 V1', 'GS Total':'V15 / independent Poisson sum'}
MISSING = {'-', '—', 'N/A', 'OFF', 'SUSPENDED', 'NOT OFFERED'}


def parse(raw, date, schedule, tolerance=15):
    """Only fixed-width blocks and explicit missing tokens; no inferred or stale prices."""
    day = dt.date.fromisoformat(date)
    if not 0 <= tolerance <= 15 or schedule['date_ct'] != date or schedule['full_slate_attested'] is not True or not schedule.get('source'):
        raise ValueError('invalid or unattested schedule')
    games = {}
    partial_update = schedule.get('partial_update') is True
    states = ('PRE','STARTED') if partial_update else ('PRE',)
    captured = None
    if partial_update:
        captured = dt.datetime.fromisoformat(schedule['captured_utc'].replace('Z','+00:00'))
        if captured.tzinfo is None: raise ValueError('partial update requires capture timezone')
    teams = set(pb.TEAMS.values())
    for g in schedule['games']:
        k = (g['away'],g['home']); t = dt.datetime.fromisoformat(g['start_utc'].replace('Z','+00:00'))
        if k in games or k[0] == k[1] or not set(k) <= teams or t.tzinfo is None or t.astimezone(pb.CT).date() != day or g['state'] not in states:
            raise ValueError('invalid or non-pregame schedule')
        games[k] = (g,t)
    x = [v.strip() for v in raw.decode('utf-8-sig').splitlines() if v.strip()]
    if x and x[-1] == 'American Odds': x.pop()
    header = []
    if x and x[0] in ('Spread','iSpread'): header,x = pb.split_gs_header(x,day)
    if not x or len(x)%15: raise ValueError('partial mode requires fixed-width game blocks with explicit missing tokens')
    board, blocked, coverage, seen = [], [], [], set()
    first = None
    def optional(v, fn): return None if v.upper() in MISSING else fn(v)
    def row(k, t, market, selection, line, odds, reason, model):
        return dict(tip_ct=t.astimezone(pb.CT).strftime('%I:%M %p CT').lstrip('0'),start_utc=pb.iso(t),game=' @ '.join(k),market=market,selection=selection,line=line,american_odds=odds,model=model,tier='Not Scored',scoring_status=reason,authorized_stake_usd=0,quote_source=pb.SOURCE,quote_status='USER_PASTED_UNAUTHENTICATED' if odds is not None else 'QUOTE_UNAVAILABLE')
    def slots(k,t,q,reason):
        for m,sel,l,o in q:
            for mod in MODELS: blocked.append(row(k,t,m,sel,l,o,reason,mod))
    for i in range(0,len(x),15):
        block=x[i:i+15]; d,t,al,ap,hl,hp,am,hm,ol,op,ul,up,an,hn,extras=block
        k=(pb.TEAMS[an],pb.TEAMS[hn]); a,h=k
        if k not in games or k in seen or dt.datetime.strptime(d,'%m/%d/%Y').date()!=day or not re.fullmatch(r'\+\s*\d+',extras): raise ValueError('unmatched, duplicate or malformed game')
        seen.add(k); g,official=games[k]; book=dt.datetime.combine(day,dt.datetime.strptime(t,'%I:%M %p').time(),pb.CT)
        if abs((book-official).total_seconds())>tolerance*60: raise ValueError('start time mismatch')
        start=min(book,official)
        if g['state'] != 'PRE' or (captured is not None and captured >= start):
            raise ValueError('pasted game already started or past pregame cutoff')
        pa,ph=optional(al,lambda v:pb.line(v,True)),optional(hl,lambda v:pb.line(v,True))
        over,under=optional(ol,lambda v:pb.total(v,'o')),optional(ul,lambda v:pb.total(v,'u'))
        if (pa is not None and abs(pa)!=1.5) or (ph is not None and abs(ph)!=1.5) or (pa is not None and ph is not None and pa!=-ph) or (over is not None and under is not None and over!=under): raise ValueError('unsupported or unpaired main lines')
        q=[('ML',a,None,optional(am,pb.price)),('ML',h,None,optional(hm,pb.price)),('PL',a if pa is None else f'{a} {pa:+g}',pa,optional(ap,pb.price)),('PL',h if ph is None else f'{h} {ph:+g}',ph,optional(hp,pb.price)),('OU','Over',over,optional(op,pb.price)),('OU','Under',under,optional(up,pb.price))]
        missing=any(v.upper() in MISSING for v in block[2:12])
        if missing:
            slots(k,start,q,'BLOCKED_INCOMPLETE_GAME_MARKETS'); state='BLOCKED_INCOMPLETE_GAME_MARKETS'
        else:
            subset={**schedule,'games':[g]}
            normalized,_=pb.parse(('\n'.join(block)+'\n').encode(),date,subset,tolerance)
            board.extend(normalized); state='COMPLETE_GAME'
            if first is None: first=(block,subset)
        coverage.append(dict(game=' @ '.join(k),status=state,start_utc=pb.iso(start),priced_sides=sum(v[3] is not None and (v[0]=='ML' or v[2] is not None) for v in q)))
    for k,(g,t) in games.items():
        if k in seen: continue
        reason = 'BLOCKED_GAME_ALREADY_STARTED' if g['state'] == 'STARTED' or (captured is not None and captured >= t) else 'BLOCKED_GAME_NOT_IN_PASTE'
        slots(k,t,[('ML',k[0],None,None),('ML',k[1],None,None),('PL',k[0],None,None),('PL',k[1],None,None),('OU','Over',None,None),('OU','Under',None,None)],reason)
        coverage.append(dict(game=' @ '.join(k),status=reason,start_utc=pb.iso(t),priced_sides=0))
    if not board: raise ValueError('no complete games; frozen V11 cannot score without full paired markets')
    spec=None
    if header:
        block,subset=first
        _,spec=pb.parse(('\n'.join(header+block)+'\n').encode(),date,subset,tolerance)
        if blocked:
            t=min(t for _,t in games.values())
            for c in spec['contracts']:
                blocked.append(row(('Away Goals','Home Goals'),t,c['market'],c['selection'],c['line'],c['american_odds'],'BLOCKED_GRAND_SALAMI_INCOMPLETE_SLATE',GS_MODELS[c['market']]))
            spec=None
        else: spec['game_ids']=[g['game_id'] for g in sorted(board,key=lambda g:(g['start_utc'],g['game_id']))]
    return sorted(board,key=lambda g:(g['start_utc'],g['game_id'])),spec,blocked,sorted(coverage,key=lambda r:(r['start_utc'],r['game']))
