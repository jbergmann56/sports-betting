"""Normalize a native Bovada capture directory to V1 inputs; never score or authorize."""
from __future__ import annotations
import csv
import hashlib
import json
import math
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

TEAMS = dict(zip('ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAX KC LA LAC LV MIA MIN NE NO NYG NYJ PHI PIT SEA SF TB TEN WAS'.split(), 'Arizona Cardinals|Atlanta Falcons|Baltimore Ravens|Buffalo Bills|Carolina Panthers|Chicago Bears|Cincinnati Bengals|Cleveland Browns|Dallas Cowboys|Denver Broncos|Detroit Lions|Green Bay Packers|Houston Texans|Indianapolis Colts|Jacksonville Jaguars|Kansas City Chiefs|Los Angeles Rams|Los Angeles Chargers|Las Vegas Raiders|Miami Dolphins|Minnesota Vikings|New England Patriots|New Orleans Saints|New York Giants|New York Jets|Philadelphia Eagles|Pittsburgh Steelers|Seattle Seahawks|San Francisco 49ers|Tampa Bay Buccaneers|Tennessee Titans|Washington Commanders'.split('|')))
ALIASES = {**{v:k for k,v in TEAMS.items()}, **{k:k for k in TEAMS}}
MARKETS = {'Moneyline':('2W-12',('Away','Home')), 'Spread':('2W-HCAP',('Away','Home')), 'Total':('2W-OU',('Over','Under'))}
SIDES = [(m,s) for m,(_,ss) in MARKETS.items() for s in ss]
TYPES = dict(Away='A',Home='H',Over='O',Under='U')
CT, ET = ZoneInfo('America/Chicago'), ZoneInfo('America/New_York')
FIELDS = 'game_key event_id matchup tip_ct bet market side line odds model bookmaker book_quote_utc quote_observed_utc quote_timestamp_basis source_url source_archive_member raw_sha256 market_id outcome_id price_id capture_quote_id source_attempt_id snapshot_as_of_utc'.split()

def ts(s):
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('Naive timestamp')
    return d.astimezone(timezone.utc)

def num(x):
    if x in ('',None): return None
    if str(x).upper() in ('EV','EVEN'): return 100.
    v=float(x)
    if not math.isfinite(v): raise ValueError('Nonfinite quote')
    return v

def rows(path):
    with Path(path).open(newline='',encoding='utf-8') as f: return list(csv.DictReader(f))

def digest(data): return hashlib.sha256(data).hexdigest()

def raw_side(event,m,s,asof):
    key=MARKETS[m][0]
    names=[c.get('name','') for c in event.get('competitors',[])]
    if any(n.startswith('Away ') for n in names) and any(n.startswith('Home ') for n in names):
        return ('SPECIAL_NON_GAME',None,None,None,None,None,None)
    candidates=[x for g in event.get('displayGroups',[]) for x in g.get('markets',[]) if x.get('key')==key and x.get('period',{}).get('main')]
    pre=[x for x in candidates if not x['period'].get('live')]
    started=event.get('live') or datetime.fromtimestamp(event['startTime']/1000,timezone.utc)<=asof
    market=(pre or candidates or [None])[0]
    if market is None: return ('NOT_PREGAME' if started else 'NOT_OFFERED',None,None,None,None,None,None)
    outcome=next((o for o in market.get('outcomes',[]) if o.get('type')==TYPES[s]),None)
    if outcome is None: return ('NOT_OFFERED',str(market['id']),None,None,None,None,None)
    price=outcome.get('price') or {}; line=num(price.get('handicap')) if m!='Moneyline' else None
    try: odds=num(price.get('american'))
    except ValueError: odds=None
    if odds is not None and (abs(odds)<100 or odds%1): odds=None
    status=('NOT_PREGAME' if started or not pre else 'SUSPENDED' if market.get('status')!='O' or outcome.get('status')!='O' else 'NOT_OFFERED' if odds is None or (m!='Moneyline' and line is None) else 'OFFERED_PREGAME')
    return status,str(market['id']),str(outcome['id']),str(price['id']) if price.get('id') else None,line,odds,outcome.get('description')

def load_attempts(root):
    out={}
    for path in sorted(root.glob('*.meta.json')):
        m=json.loads(path.read_text()); aid=m['attempt_id']
        if aid in out: raise ValueError('Duplicate attempt ID')
        if m.get('sport')!='NFL' or m.get('outcome')!='OK': continue
        name=m['body_file']
        if Path(name).name!=name: raise ValueError('Unsafe body path')
        raw=(root/name).read_bytes()
        if digest(raw)!=m['body_sha256'] or len(raw)!=m['body_bytes']: raise ValueError('Raw capture checksum/size mismatch')
        u=urlparse(m['url'])
        if u.scheme!='https' or u.hostname not in ('www.bovada.lv','bovada.lv') or m['http_status']!=200: raise ValueError('Invalid capture source')
        events=[e for g in json.loads(raw) for e in g['events'] if e.get('type','GAMEEVENT')=='GAMEEVENT']
        index={str(e['id']):e for e in events}
        if len(index)!=len(events): raise ValueError('Duplicate raw event')
        out[aid]=(m,index)
    return out

def convert(root,reference,season,week,cutoff,max_age_seconds=900):
    root=Path(root); cutoff=ts(cutoff); attempts=load_attempts(root)
    schedule={}
    for r in rows(reference):
        if int(r['week'])!=week or not r['game_id'].startswith(f'{season}_'): continue
        k=tuple(r['game_id'].split('_')[-2:])
        if k in schedule: raise ValueError('Duplicate schedule matchup')
        schedule[k]=r
    board=[r for r in rows(root/'quotes.csv') if r['sport']=='NFL']; groups=defaultdict(dict)
    for r in board:
        k=(r['market'],r['side']); eid=r['event_id']
        if not eid or k not in SIDES or k in groups[eid]: raise ValueError('Invalid or duplicate capture side')
        groups[eid][k]=r
    if not groups: raise ValueError('Empty NFL capture')
    all_rows=[]; ready=[]; blocked={}
    for eid,group in groups.items():
        first=next(iter(group.values())); aid=first['source_attempt_id']; meta,events=attempts[aid]; event=events[eid]
        observed=ts(meta['received_utc']); snapshot=ts(meta['snapshot_as_of_utc']); start=datetime.fromtimestamp(event['startTime']/1000,timezone.utc)
        if meta.get('requested_utc') and ts(meta['requested_utc'])>observed: raise ValueError('Request after receipt')
        reasons=[]; game=[]
        comps=event.get('competitors',[]); away=next((c['name'] for c in comps if c.get('home') is False),''); home=next((c['name'] for c in comps if c.get('home') is True),'')
        a,h=ALIASES.get(away),ALIASES.get(home); ref=schedule.get((a,h))
        if not ref: reasons.append('UNMATCHED_TARGET_WEEK_GAME')
        elif ref.get('kickoff_independently_verified','').lower()!='true' or datetime.fromisoformat(ref['gameday']+'T'+ref['gametime_et']).replace(tzinfo=ET).astimezone(timezone.utc)!=start: reasons.append('KICKOFF_NOT_VERIFIED_OR_MISMATCH')
        if event.get('live') or observed>=start or cutoff>=start: reasons.append('GAME_STARTED_OR_LIVE')
        if snapshot>observed or observed>cutoff: reasons.append('INVALID_CAPTURE_CHRONOLOGY')
        if (cutoff-snapshot).total_seconds()>max_age_seconds or (meta.get('cdn_age_seconds') is not None and not 0<=meta['cdn_age_seconds']<=max_age_seconds): reasons.append('STALE_CAPTURE')
        for m,s in SIDES:
            r=group.get((m,s)); status,mid,oid,pid,line,odds,selection=raw_side(event,m,s,snapshot)
            if r is None: reasons.append('MISSING_CAPTURE_SIDE'); status='MISSING_CAPTURE_SIDE'; line=odds=mid=oid=pid=None
            else:
                if r['source_attempt_id']!=aid or ts(r['start_utc'])!=start or ts(r['snapshot_as_of_utc'])!=snapshot or r['description']!=event['description'] or r['live']!=first['live'] or r['physical_game']!=first['physical_game']: raise ValueError('Inconsistent capture identity')
                actual=(r['quote_status'],r['market_id'] or None,r['outcome_id'] or None,r['price_id'] or None,num(r['line']),num(r['odds_american']),r['selection'] or None)
                if actual!=(status,mid,oid,pid,line,odds,selection): raise ValueError('CSV/raw contract mismatch: '+eid+' '+m+' '+s)
            if status!='OFFERED_PREGAME': reasons.append(status)
            if status=='OFFERED_PREGAME' and not pid: reasons.append('MISSING_PRICE_ID')
            sel=(a or away) if s=='Away' else (h or home) if s=='Home' else s
            bet=f'{sel} ML' if m=='Moneyline' else f'{sel} {line:+g}' if m=='Spread' and line is not None else f'{sel} {line:g}' if line is not None else sel
            qid='BOVADA_CAPTURE:'+digest(json.dumps([aid,meta['body_sha256'],eid,m,s,pid],separators=(',',':')).encode())
            v=dict(game_key=ref['game_id'] if ref else '',event_id=eid,matchup=f'{a or away} @ {h or home}',tip_ct=start.astimezone(CT).strftime('%Y-%m-%d %H:%M CT'),bet=bet,market=m,side=s,line=line,odds=odds,model='CHAMPION',bookmaker='Bovada',book_quote_utc='',quote_observed_utc=observed.isoformat(),quote_timestamp_basis='RESPONSE_OBSERVED_NOT_BOOK_EFFECTIVE',source_url=meta['url'],source_archive_member=meta.get('source_archive_member',meta['body_file']),raw_sha256=meta['body_sha256'],market_id=mid,outcome_id=oid,price_id=pid,capture_quote_id=qid,source_attempt_id=aid,snapshot_as_of_utc=snapshot.isoformat(),quote_status=status,original_status_detail=r['status_detail'] if r else 'CSV side absent')
            game.append(v)
        if first['physical_game']!='1' or first['live']!='0': reasons.append('NON_PREGAME_OR_NON_PHYSICAL')
        if not reasons:
            if abs(game[2]['line']+game[3]['line'])>1e-9 or abs(game[4]['line']-game[5]['line'])>1e-9: reasons.append('NONMIRRORED_HANDICAPS')
        reasons=sorted(set(reasons))
        if reasons: blocked[eid]=reasons
        for v in game: v.update(input_status='BLOCKED' if reasons else 'READY_FOR_RESEARCH_GATE',input_blockers=';'.join(reasons))
        all_rows.extend(game)
        if not reasons: ready.extend({k:v[k] for k in FIELDS} for v in game)
    if len({r['capture_quote_id'] for r in all_rows})!=len(all_rows): raise ValueError('Duplicate capture quote identity')
    return all_rows,ready,dict(status='NORMALIZED_NOT_CERTIFIED',production_authority=False,season=season,week=week,cutoff_utc=cutoff.isoformat(),events=len(groups),all_contracts=len(all_rows),ready_contracts=len(ready),blocked_games=blocked,unrepresented_schedule_games=sorted(set(r['game_id'] for r in schedule.values())-{r['game_key'] for r in all_rows}),reference_sha256=digest(Path(reference).read_bytes()),capture_csv_sha256=digest((root/'quotes.csv').read_bytes()))

def export(root,reference,season,week,cutoff,output):
    all_rows,ready,report=convert(root,reference,season,week,cutoff)
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    for name,data,fields in [('all_capture_contracts.csv',all_rows,list(all_rows[0])),('v1_quotes.csv',ready,FIELDS)]:
        with (output/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)
    (output/'capture_report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
