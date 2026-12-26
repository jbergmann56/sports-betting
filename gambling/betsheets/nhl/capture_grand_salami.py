"""Strict Grand Salami adapter over the shared client's archived raw responses.

The shared event parser deliberately erases special-market quotes. Recover them
only from the exact selected capture attempt, never from an older better board.
Unknown feed schemas/rules remain blocked. No network or model logic here.
"""
import datetime as dt
import json
import math

from . import pasted_board as pb
from .capture_intake import timestamp, FULL_PERIODS
from gambling.bovada.transport import feed_events

PREGAME_EVENT_STATUSES={'U','O'}   # kept equal to capture_intake.PREGAME_EVENT_STATUSES
KEYS={'2W-12':('A','H'),'2W-HCAP':('A','H'),'2W-OU':('O','U')}


def parse_event(raw, date, asof, meta, schedule, max_age):
    if not 0<max_age<=900:raise ValueError('invalid freshness limit')
    day=dt.date.fromisoformat(date)
    # The exact dated all-games-official-time rule, in the title (older feed) or in the event notes (Dec 2026 feed:
    # description 'Away Goals @ Home Goals', notes 'NHL Grand Salami - 12/26/2026 - All games must go official time').
    title='NHL Grand Salami - '+day.strftime('%m/%d/%y')+' - All games must go official time'   # V11 paste header
    rules={title,'NHL Grand Salami - '+day.strftime('%m/%d/%Y')+' - All games must go official time'}
    if raw.get('description') not in rules and not (
            raw.get('description')=='Away Goals @ Home Goals' and str(raw.get('notes') or '').strip() in rules):
        raise ValueError('exact dated official-time rule not established')
    competitors=raw.get('competitors') or []
    if len(competitors)!=2 or {(c.get('home'),c.get('name')) for c in competitors}!={(False,'Away Goals'),(True,'Home Goals')}:
        raise ValueError('ambiguous aggregate sides')
    # Bovada marks real pregame events 'U' ('O' near start); open prices are checked per market and outcome below.
    # Same pregame set as capture_intake (PR #195).
    if raw.get('type','GAMEEVENT')!='GAMEEVENT' or raw.get('status') not in PREGAME_EVENT_STATUSES or raw.get('live') is not False:
        raise ValueError('aggregate event not open pregame')
    if schedule.get('date_ct')!=date or schedule.get('full_slate_attested') is not True or not schedule.get('source'):
        raise ValueError('full slate attestation missing')
    games=schedule['games']
    if not games or any(g['state']!='PRE' or timestamp(g['start_utc']).astimezone(pb.CT).date()!=day for g in games):
        raise ValueError('slate not wholly pregame')
    first=min(timestamp(g['start_utc']) for g in games)
    start=dt.datetime.fromtimestamp(int(raw['startTime'])/1000,dt.timezone.utc)
    if start.astimezone(pb.CT).date()!=day or abs((start-first).total_seconds())>900:
        raise ValueError('aggregate start inconsistent with first scheduled game')
    snap=timestamp(meta['snapshot_as_of_utc']); received=timestamp(meta['received_utc'])
    server=timestamp(meta['server_date_utc']); age=meta['cdn_age_seconds']
    if (meta.get('outcome')!='OK' or meta.get('sport')!='NHL' or meta.get('http_status')!=200
            or type(age) is not int or age<0 or server-dt.timedelta(seconds=age)!=snap
            or not snap<=received<=asof<min(first,start) or not 0<=(asof-snap).total_seconds()<=max_age):
        raise ValueError('aggregate source time/freshness not established')
    markets={}
    for group in raw.get('displayGroups') or []:
        for m in group.get('markets') or []:
            key=m.get('key'); period=m.get('period') or {}
            if key not in KEYS or period.get('main') is not True or period.get('live') is not False:
                continue
            if str(period.get('description','')).strip().lower() not in FULL_PERIODS | {'grand salami'}:
                raise ValueError('unsupported aggregate period')
            if key in markets:raise ValueError('duplicate aggregate main market')
            markets[key]=m
    if set(markets)!=set(KEYS):raise ValueError('all three aggregate market pairs required')
    pairs={}
    for key,m in markets.items():
        if m.get('status')!='O':raise ValueError('aggregate market suspended')
        outcomes=m.get('outcomes') or []
        if len(outcomes)!=2 or {o.get('type') for o in outcomes}!=set(KEYS[key]):
            raise ValueError('aggregate pair ambiguous')
        q={}
        for o in outcomes:
            if o.get('status')!='O':raise ValueError('aggregate outcome suspended')
            price=o.get('price') or {}
            v=str(price.get('american','')).strip()
            if v.upper()!='EVEN' and not v.startswith(('+','-')) and v.isdecimal():v='+'+v
            odds=pb.price(v)
            line=None
            if key!='2W-12':
                line=float(price['handicap'])
                if not math.isfinite(line) or line*2!=round(line*2):raise ValueError('invalid aggregate line')
                if key=='2W-OU' and line<=0:raise ValueError('invalid aggregate total')
            q[o['type']]={'odds':odds,'line':line,'market_id':m.get('id'),'outcome_id':o.get('id'),'price_id':price.get('id')}
        pairs[key]=q
    a,h=pairs['2W-HCAP']['A'],pairs['2W-HCAP']['H']
    am,hm=pairs['2W-12']['A'],pairs['2W-12']['H']
    o,u=pairs['2W-OU']['O'],pairs['2W-OU']['U']
    if a['line']!=-h['line'] or o['line']!=u['line']:raise ValueError('nonmirrored aggregate pair')
    def p(q):return f"{q['odds']:+d}"
    header=['Spread',f"{a['line']:+g}",p(a),f"{h['line']:+g}",p(h),'Win',p(am),p(hm),
            'Total',f"o {o['line']:g}",p(o),f"u {u['line']:g}",p(u),'Away Goals','Home Goals','+ 0',title]
    return ('\n'.join(header)+'\n').encode(),pairs


def extract(events,attempts,date,asof,schedule,max_age=300):
    """The selected placeholder event/attempt is the sole raw authority."""
    day=dt.date.fromisoformat(date)
    selected=[]; undated=[]
    for e in events:
        if e.get('sport')!='NHL' or e.get('physical_game') is not False or e.get('away')!='Away Goals' or e.get('home')!='Home Goals':continue
        try:
            if timestamp(e.get('start_utc')).astimezone(pb.CT).date()==day:selected.append(e)
        except (ValueError,TypeError):undated.append(e.get('event_id'))
    evidence={'status':'NOT_OFFERED_OR_NOT_IDENTIFIED','live_certified':False,'candidate_ids':[e['event_id'] for e in selected]}
    if undated:
        evidence.update(status='BLOCKED_UNDATED_AGGREGATE_EVENT',undated_ids=undated);return None,evidence
    if not selected:return None,evidence
    if len(selected)!=1:
        evidence.update(status='BLOCKED_AMBIGUOUS_AGGREGATE_EVENT');return None,evidence
    e=selected[0]; p=e.get('provenance') or {}
    evidence.update(event_id=e['event_id'],attempt_id=p.get('attempt_id'))
    try:
        matched=[(m,b) for m,b in attempts if m['attempt_id']==p.get('attempt_id')]
        if len(matched)!=1:raise ValueError('selected raw attempt missing/ambiguous')
        meta,body=matched[0]
        if pb.sha(body)!=meta['body_sha256']:raise ValueError('raw aggregate capture digest mismatch')
        if any(meta.get(k)!=p.get(k) for k in ('snapshot_as_of_utc','received_utc','url')):
            raise ValueError('selected capture provenance mismatch')
        raw_events=feed_events(json.loads(body))
        candidates=[r for r in raw_events or [] if str(r.get('id'))==e['event_id']]
        if len(candidates)!=1:raise ValueError('selected raw event missing/ambiguous')
        header,pairs=parse_event(candidates[0],date,asof,meta,schedule,max_age)
        evidence.update(status='CAPTURED_COMPLETE_PAIRS_RESEARCH',snapshot_as_of_utc=meta['snapshot_as_of_utc'],
                        received_utc=meta['received_utc'],book_start_utc=e['start_utc'],source_url=meta['url'],
                        body_sha256=meta['body_sha256'],header_sha256=pb.sha(header),pairs=pairs,
                        membership_basis='CALLER_ATTESTED_FULL_SCHEDULE_AND_EXPLICIT_ALL_GAMES_RULE')
        return header,evidence
    except (ValueError,TypeError,KeyError,OverflowError,OSError) as exc:
        evidence.update(status='BLOCKED_AGGREGATE_EVIDENCE',reason=str(exc));return None,evidence
