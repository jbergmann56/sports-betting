"""Adapt the shared Bovada public-feed capture into saved-input NHL research.

No second HTTP client; no fabricated prices, no live/wager certification.
The general Bovada parser intentionally excludes aggregate specials.
"""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

from . import pasted_board as pb, run_paste

SOURCE = 'Shared Bovada public-feed capture; timestamped saved-input research'
# Bovada event-level status of a pregame NHL game. Every shared-feed capture on the scheduler machine from
# 2026-12-20 to 2026-12-26 shows pregame events as 'U' (all sports), with 'O' on a few events close to start;
# open prices are marked by the market/outcome status 'O', which the shared parser already checks
# (OFFERED_PREGAME). Requiring the event itself to be 'O' rejected all 11 games on 2026-12-26, the first NHL game
# day for this adapter ("no fresh eligible captured games"). Any other event status is still refused.
PREGAME_EVENT_STATUSES = {'U', 'O'}
# The shared parser (gambling.bovada.parse) keeps the first main full-game market per type and warns about later ones.
# Bovada's v2 feeds also list alternate-line ladders, team totals and props as "main" with composite ids
# (for example 'G-2W-OU.Total Goals O/U.1191'). Ignoring those is not ambiguity. Any other warning, or a duplicate
# with a plain numeric Bovada market id, still blocks the event. A benign duplicate is accepted only when every kept
# quote comes from a numeric Bovada market id.
BENIGN_DUPLICATE = re.compile(r'^duplicate main (Moneyline|Spread|Total) market (?P<id>\S.*) ignored$')


def blocking_warnings(e):
    """Warnings that make an event ambiguous (empty list: safe to use)."""
    bad=[]
    for w in e.get('warnings') or []:
        m=BENIGN_DUPLICATE.match(w)
        if not m or m.group('id').strip().isdigit():
            bad.append(w)
    if (e.get('warnings') and not bad
            and not all(str(q.get('market_id') or '').isdigit() for q in e.get('quotes') or [])):
        bad.append('benign duplicate claimed but a kept quote has no numeric Bovada market id')
    return bad
# Owner decision 2026-12-28 (Codex recommendation 12/28 1F): when the official schedule is a partial update
# (``partial_update: true``, written by ``official_schedule --allow-partial``), games already started are excluded
# from fresh scoring and the remaining pregame games are scored with fresh verified quotes. Earlier runs are never
# touched; Grand Salami is never freshly scored on a partial slate (see main). No pregame game left is an explicit
# NO_ELIGIBLE_PREGAME_GAMES receipt, not a failure.
NO_ELIGIBLE = 'NO_ELIGIBLE_PREGAME_GAMES'
EXIT_NO_ELIGIBLE = 4


class NoEligiblePregameGames(ValueError):
    pass


FULL_PERIODS = {'game','full game','game (incl. overtime)','game (including overtime)','game (incl overtime)'}


def timestamp(v):
    if not isinstance(v,str): raise ValueError('missing capture timestamp')
    t=dt.datetime.fromisoformat(v.replace('Z','+00:00'))
    if t.tzinfo is None: raise ValueError('timestamp missing timezone')
    return t


def prepare(events, schedule, date, asof, max_age=300, tolerance=15):
    """Use a single captured event for all six slots; reject stale/ambiguous input."""
    if not 0<max_age<=900 or not 0<=tolerance<=15: raise ValueError('invalid freshness/tolerance')
    day=dt.date.fromisoformat(date)
    if schedule['date_ct']!=date or schedule['full_slate_attested'] is not True or not schedule.get('source'):
        raise ValueError('attested schedule required')
    expected={}; started={}
    partial=schedule.get('partial_update') is True
    names={code:name for name,code in pb.TEAMS.items()}
    for g in schedule['games']:
        k=(g['away'],g['home']); t=timestamp(g['start_utc'])
        if k in expected or k in started or k[0]==k[1] or not set(k)<=set(names) or t.astimezone(pb.CT).date()!=day:
            raise ValueError('invalid/non-pregame schedule')
        if g['state']=='STARTED' and partial:
            started[k]=(t,'OFFICIAL_SCHEDULE_STARTED');continue
        if g['state']!='PRE':raise ValueError('invalid/non-pregame schedule')
        if t<=asof:
            if not partial:raise ValueError('this adapter requires the full slate before first tipoff')
            started[k]=(t,'SCHEDULED_START_BEFORE_CAPTURE');continue
        expected[k]=t
    if not expected and not started: raise ValueError('empty schedule')
    if not expected: raise NoEligiblePregameGames('every scheduled game has started; no pregame game to score')
    seen=set(); ids=set(); accepted=[]; rejected=[]; lines=[]; specials=[]
    def code(v):
        if v in names:return v
        key=' '.join(str(v).replace('Montréal','Montreal').replace('Utah Hockey Club','Utah Mammoth').split())
        return pb.TEAMS.get(key)
    for e in events:
        if e['sport']!='NHL':continue
        if not e['physical_game']:
            specials.append(e['event_id']);continue
        book=timestamp(e['start_utc'])
        if book.astimezone(pb.CT).date()!=day:continue
        k=(code(e['away']),code(e['home']))
        if k in started and k not in seen:   # a started game is excluded evidence, never freshly scored
            seen.add(k);ids.add(e['event_id']);continue
        if k not in expected or k in seen or e['event_id'] in ids:
            raise ValueError('unexpected or duplicate physical game')
        seen.add(k);ids.add(e['event_id'])
        try:
            if e['live'] or e['event_status'] not in PREGAME_EVENT_STATUSES or blocking_warnings(e):raise ValueError('non-pregame or ambiguous event')
            if abs((book-expected[k]).total_seconds())>tolerance*60:raise ValueError('schedule start mismatch')
            if book.second or book.microsecond:raise ValueError('book start not minute aligned')
            p=e['provenance']; snap=timestamp(p['snapshot_as_of_utc']); received=timestamp(p['received_utc'])
            if not p.get('attempt_id') or not p.get('url') or not (snap<=received<=asof<min(book,expected[k])) or not 0<=(asof-snap).total_seconds()<=max_age:
                raise ValueError('unknown, stale, future or started capture')
            q={}
            for r in e['quotes']:
                key=(r['market'],r['side'])
                if key in q:raise ValueError('duplicate quote slot')
                q[key]=r
            slots=[('Moneyline','Away'),('Moneyline','Home'),('Spread','Away'),('Spread','Home'),('Total','Over'),('Total','Under')]
            if set(q)!=set(slots):raise ValueError('missing expected quote slots')
            def offered(key):
                r=q[key]
                if r['quote_status']!='OFFERED_PREGAME':return None,None
                if str(r.get('period','')).strip().lower() not in FULL_PERIODS:raise ValueError('unsupported period')
                o=pb.price(f"{int(r['odds_american']):+d}")
                if o!=r['odds_american']:raise ValueError('invalid price')
                line=None if key[0]=='Moneyline' else float(r['line'])
                if key[0]=='Spread' and abs(line)!=1.5:raise ValueError('alternate puck line')
                if key[0]=='Total' and (line<=0 or line*2!=round(line*2)):raise ValueError('unsupported total line')
                return o,line
            am,hm,ap,hp,over,under=[offered(key) for key in slots]
            if ap[1] is not None and hp[1] is not None and ap[1]!=-hp[1]:raise ValueError('nonmirrored spread')
            if over[1] is not None and under[1] is not None and over[1]!=under[1]:raise ValueError('nonmirrored total')
            def price(v):return 'N/A' if v[0] is None else f'{v[0]:+d}'
            def line(v,prefix=''):return 'N/A' if v[1] is None else (prefix+f'{v[1]:g}' if prefix else f'{v[1]:+g}')
            lines.extend([day.strftime('%m/%d/%Y'),book.astimezone(pb.CT).strftime('%I:%M %p'),
                          line(ap),price(ap),line(hp),price(hp),price(am),price(hm),
                          line(over,'o '),price(over),line(under,'u '),price(under),
                          names[k[0]],names[k[1]],'+ 0'])
            accepted.append({'game':' @ '.join(k),'event_id':e['event_id'],'book_start_utc':pb.iso(book),
                             'schedule_start_utc':pb.iso(expected[k]),'snapshot_as_of_utc':pb.iso(snap),
                             'received_utc':pb.iso(received),'event_last_modified_utc':e.get('last_modified_utc'),
                             'attempt_id':p['attempt_id'],'source_url':p['url'],'quotes':e['quotes']})
        except (KeyError,TypeError,ValueError,OverflowError) as ex:
            rejected.append({'game':' @ '.join(k),'event_id':e['event_id'],'reason':str(ex)})
    if not accepted:raise ValueError('no fresh eligible captured games')
    return ('\n'.join(lines)+'\n').encode(),dict(source=SOURCE,accepted=accepted,rejected=rejected,
        slate_mode='PARTIAL' if started else 'FULL',
        excluded_started=[dict(game=' @ '.join(k),start_utc=pb.iso(t),reason=why) for k,(t,why) in sorted(started.items(),key=lambda x:(x[1][0],x[0]))],
        missing_games=[' @ '.join(k) for k in sorted(set(expected)-seen)],special_event_ids=specials,
        grand_salami_status='NOT_PARSED_BY_SHARED_FEED_ADAPTER',as_of_utc=pb.iso(asof),
        max_age_seconds=max_age,live_certified=False)


def grand_salami(evidence,events,run_dir,date,asof,schedule,max_age):
    """Grand Salami header and evidence. Never freshly scored on a partial slate (after first puck or with any game
    excluded); earlier Grand Salami records stay as issued, with no repricing."""
    if evidence['slate_mode']=='PARTIAL':
        return None,{'status':'BLOCKED_PARTIAL_SLATE_AFTER_FIRST_PUCK','live_certified':False,
                     'reason':'partial-slate refresh: the aggregate needs every game pregame'}
    from gambling.bovada.capture import load_attempts
    from .capture_grand_salami import extract
    return extract(events,load_attempts(run_dir),date,asof,schedule,max_age)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--live',action='store_true');mode.add_argument('--capture-dir',type=Path)
    for k in ('archive','schedule','nhl-db','accounts-db','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--date',required=True);p.add_argument('--max-age',type=int,default=300)
    p.add_argument('--external-spec',type=Path,action='append',default=[]);p.add_argument('--csv-only',action='store_true')
    p.add_argument('--excel-timeout',type=int,default=180)
    a=p.parse_args(argv)
    from gambling.bovada import fetch_board,replay_run,FetchConfig
    if a.live and a.date!=dt.datetime.now(pb.CT).date().isoformat():raise ValueError('live capture requires current CT date')
    if not 0<a.max_age<=900:raise ValueError('invalid max age')
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    receipt={'status':'STARTED','mode':'LIVE_HTTP_ATTEMPT' if a.live else 'ARCHIVED_CAPTURE_REPLAY','live_certified':False}
    def save():(out/'capture_receipt.json').write_text(json.dumps(receipt,indent=2))
    try:
        run=fetch_board(['NHL'],out/'captures',config=FetchConfig(max_age_seconds=a.max_age)) if a.live else replay_run(a.capture_dir)
        receipt['run_id']=run.run_id
        receipt['capture_manifest']=run.manifest()
        if run.sports['NHL'].status!='OK':raise ValueError('shared fetcher returned no usable NHL board')
        asof=dt.datetime.now(dt.timezone.utc) if a.live else run.finished_utc
        sch=a.schedule.read_bytes()
        events=run.board(); schedule=json.loads(sch)
        try:
            raw,evidence=prepare(events,schedule,a.date,asof,a.max_age)
        except NoEligiblePregameGames as ex:
            receipt.update(status=NO_ELIGIBLE,detail=str(ex),slate_mode='PARTIAL');save();return EXIT_NO_ELIGIBLE
        header,gs=grand_salami(evidence,events,run.run_dir,a.date,asof,schedule,a.max_age)
        evidence['grand_salami']=gs
        evidence['grand_salami_status']=gs['status']
        if header is not None:raw=header+raw
        evidence.update(raw_sha256=pb.sha(raw),schedule_sha256=pb.sha(sch),run_id=run.run_id,mode=receipt['mode'])
        (out/'capture_derived.txt').write_bytes(raw)
        (out/'capture_evidence.json').write_text(json.dumps(evidence,indent=2))
        args=['--date',a.date,'--archive',str(a.archive),'--paste',str(out/'capture_derived.txt'),'--schedule',str(a.schedule),
              '--nhl-db',str(a.nhl_db),'--accounts-db',str(a.accounts_db),'--output',str(out/'scored'),'--allow-partial','--excel-timeout',str(a.excel_timeout)]
        for spec in a.external_spec:args+=['--external-spec',str(spec)]
        if a.csv_only:args+=['--csv-only']
        status=run_paste.main(args,capture_context=evidence)
        from .delivery import DELIVERY_FAILED
        if status not in (0,DELIVERY_FAILED):raise ValueError('saved-input scorer did not complete')
        receipt['delivery_status']='FAILED_RETRYABLE' if status==DELIVERY_FAILED else ('NOT_REQUESTED' if a.csv_only else 'COMPLETE')
        # Do not advertise an expired capture as a current board. Preserve research files.
        if a.live:
            now=dt.datetime.now(dt.timezone.utc)
            if any(not 0<=(now-timestamp(e['snapshot_as_of_utc'])).total_seconds()<=a.max_age or now>=min(timestamp(e['book_start_utc']),timestamp(e['schedule_start_utc'])) for e in evidence['accepted']+([gs] if header is not None else [])):
                receipt['status']='BLOCKED_STALE_OR_STARTED_DURING_SCORE';save();return 3
        receipt['slate_mode']=evidence['slate_mode']
        receipt['status']='COMPLETE_SAVED_INPUT_RESEARCH';save();return status
    except Exception as ex:
        receipt.update(status='FAILED',error=str(ex));save();raise

if __name__=='__main__':raise SystemExit(main())
