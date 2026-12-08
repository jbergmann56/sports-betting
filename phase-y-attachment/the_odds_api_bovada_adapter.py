#!/usr/bin/env python3
"""Phase Y retry: strictly normalize timestamped The Odds API NFL Bovada odds.

Source time semantics: market.last_update is the last time *The Odds API* saw
Bovada odds for that market, NOT a Bovada-origin signed market-update time.

Only --fetch uses actual authenticated HTTPS. --input-json is replay evidence;
its records can never be labelled verified-live. No betting authorization is
performed, no actual wagers or P&L generated.
"""
from __future__ import annotations
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen

SPORT='americanfootball_nfl'
BOOK='bovada'
API_ENDPOINT=f'https://api.the-odds-api.com/v4/sports/{SPORT}/odds'
PROVIDER_DOCS='https://the-odds-api.com/liveapi/guides/v4/'

def parse_dt(s):
    if not isinstance(s,str) or not s: raise ValueError('MISSING_TIMESTAMP')
    out=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
    if out.tzinfo is None:raise ValueError('TIMEZONE_MISSING')
    return out.astimezone(dt.timezone.utc)

def iso(t):return t.astimezone(dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')

def canonical(s):return ' '.join(str(s).lower().replace('.', '').replace('-', ' ').split())

TEAM_NAMES={
 'ARI':'Arizona Cardinals','ATL':'Atlanta Falcons','BAL':'Baltimore Ravens',
 'BUF':'Buffalo Bills','CAR':'Carolina Panthers','CHI':'Chicago Bears',
 'CIN':'Cincinnati Bengals','CLE':'Cleveland Browns','DAL':'Dallas Cowboys',
 'DEN':'Denver Broncos','DET':'Detroit Lions','GB':'Green Bay Packers',
 'HOU':'Houston Texans','IND':'Indianapolis Colts','JAX':'Jacksonville Jaguars',
 'KC':'Kansas City Chiefs','LA':'Los Angeles Rams','LAC':'Los Angeles Chargers',
 'LV':'Las Vegas Raiders','MIA':'Miami Dolphins','MIN':'Minnesota Vikings',
 'NE':'New England Patriots','NO':'New Orleans Saints','NYG':'New York Giants',
 'NYJ':'New York Jets','PHI':'Philadelphia Eagles','PIT':'Pittsburgh Steelers',
 'SEA':'Seattle Seahawks','SF':'San Francisco 49ers','TB':'Tampa Bay Buccaneers',
 'TEN':'Tennessee Titans','WAS':'Washington Commanders'
}
TEAM_ALT={'la rams':'Los Angeles Rams','las vegas raiders':'Las Vegas Raiders',
 'jacksonville jaguars':'Jacksonville Jaguars','new york giants':'New York Giants',
 'ny giants':'New York Giants','ny jets':'New York Jets',
 'washington football team':'Washington Commanders',
 'san francisco 49ers':'San Francisco 49ers'}
KNOWN_TEAMS={canonical(k):v for k,v in ((name,name) for name in TEAM_NAMES.values())}
KNOWN_TEAMS.update({canonical(k):v for k,v in TEAM_ALT.items()})

def team_name(name):
    result=KNOWN_TEAMS.get(canonical(name))
    if result is None:raise ValueError('UNKNOWN_TEAM_NAME:'+str(name))
    return result

def load_registry(csv_file):
    records=list(csv.DictReader(Path(csv_file).open(newline='',encoding='utf-8-sig')))
    keys={}
    seen=set()
    for r in records:
        pair=(r['game_key'],r['market'],r['side'])
        if pair in seen:raise ValueError('DUPLICATE_ORIGINAL_CONTRACT:'+str(pair))
        seen.add(pair)
        if r['market']!='Moneyline' or r['side']!='Away':continue
        parts=r['game_key'].replace('2026_12_','').split('_')
        if len(parts)!=2 or any(part not in TEAM_NAMES for part in parts):
            raise ValueError('BAD_FIXTURE_KEY:'+r['game_key'])
        away,home=[TEAM_NAMES[x] for x in parts]
        key=(canonical(away),canonical(home))
        if key in keys:raise ValueError('DUPLICATE_FIXTURE')
        keys[key]={
           'game_key':r['game_key'],'matchup':r['matchup'],'kickoff_utc':r['kickoff_utc'],
           'kickoff_ct':r['kickoff_ct'],'away_team':away,'home_team':home}
    if len(keys)!=16 or len(records)!=96:raise ValueError('REGISTRY_INCOMPLETE')
    return keys

def valid_price(price):
    return isinstance(price,int) and not isinstance(price,bool) and (price>=100 or price<=-100)

def valid_point(p):
    return (isinstance(p,(int,float)) and not isinstance(p,bool)
            and abs(float(p))<=200
            and abs(2*float(p)-round(2*float(p)))<1e-8)

def market_decode(market, away, home):
    mk=market.get('key')
    if mk not in ('h2h','spreads','totals'):
        return [],'UNSUPPORTED_MARKET'
    outs=market.get('outcomes')
    if not isinstance(outs,list) or len(outs)!=2:return [],'INVALID_OUTCOME_COUNT'
    found={}
    for item in outs:
        price=item.get('price')
        if not valid_price(price):return [],'INVALID_AMERICAN_PRICE'
        if mk=='totals':
            n=str(item.get('name','')).lower()
            if n not in ('over','under'):return [],'WRONG_TOTAL_OUTCOME'
            side=n.capitalize()
        else:
            try:n=team_name(item.get('name',''))
            except ValueError:return [],'UNKNOWN_OUTCOME_TEAM'
            if n not in (away,home):return [],'WRONG_OUTCOME_TEAM'
            side='Away' if n==away else 'Home'
        if side in found:return [],'DUPLICATE_OUTCOME_SIDE'
        point=item.get('point')
        if mk!='h2h' and not valid_point(point):return [],'INVALID_POINT'
        if mk=='h2h' and point is not None:return [],'UNEXPECTED_ML_POINT'
        found[side]=(float(point) if point is not None else None,int(price))
    expected= {'Over','Under'} if mk=='totals' else {'Away','Home'}
    if set(found)!=expected:return [],'MISSING_SIDE'
    if mk=='spreads' and abs(found['Away'][0]+found['Home'][0])>1e-8:
        return [],'SPREAD_NOT_OPPOSITE'
    if mk=='totals' and (abs(found['Over'][0]-found['Under'][0])>1e-8 or found['Over'][0]<0):
        return [],'TOTAL_LINES_DIFFER'
    label={'h2h':'Moneyline','spreads':'Spread','totals':'Total'}[mk]
    ordered=['Over','Under'] if mk=='totals' else ['Away','Home']
    return [(label,s,found[s][0],found[s][1]) for s in ordered],None

def normalize(payload, registry, *, now, source_mode='REPLAY_NOT_LIVE', max_age_seconds=600):
    """Produce 0..96 untouched-odds quotes, plus audit rows. Never authorize wagers."""
    if not isinstance(payload,list):raise ValueError('RESPONSE_NOT_LIST')
    if source_mode not in ('LIVE_HTTPS','REPLAY_NOT_LIVE'):
        raise ValueError('UNKNOWN_SOURCE_MODE')
    out=[];audits=[];seen={};reasons=Counter()
    for idx,event in enumerate(payload):
        if not isinstance(event,dict):
            audits.append(['','', 'INVALID_EVENT','response entry not object']);continue
        if event.get('sport_key')!=SPORT:continue
        try:away=team_name(event.get('away_team'))
        except ValueError:continue
        try:home=team_name(event.get('home_team'))
        except ValueError:continue
        fixture=registry.get((canonical(away),canonical(home)))
        if fixture is None:continue
        key=fixture['game_key']
        if key in seen:
            audits.append([key,event.get('id'),'DUPLICATE_EVENT','repeat game in response'])
            reasons['DUPLICATE_EVENT']+=1
            continue
        seen[key]=event.get('id')
        try:
            commence=parse_dt(event.get('commence_time'))
            expected=parse_dt(fixture['kickoff_utc'])
            event_time_ok=abs((commence-expected).total_seconds())<=900
        except ValueError:event_time_ok=False
        before_kickoff=event_time_ok and now < commence
        bks=[x for x in event.get('bookmakers',[]) if x.get('key')==BOOK]
        if len(bks)!=1:
            audits.append([key,event.get('id'),'NO_UNIQUE_BOVADA','no single Bovada listing'])
            reasons['NO_UNIQUE_BOVADA']+=1
            continue
        bookmaker=bks[0];markets=bookmaker.get('markets',[])
        mset=set()
        for market in markets:
            mk=market.get('key')
            if mk not in ('h2h','spreads','totals'):continue
            if mk in mset:
                audits.append([key,event.get('id'),'DUPLICATE_MARKET',mk])
                reasons['DUPLICATE_MARKET']+=1
                continue
            mset.add(mk)
            sides,err=market_decode(market,away,home)
            if err:
                audits.append([key,event.get('id'),err,mk]);reasons[err]+=1
                continue
            try:
                last=parse_dt(market.get('last_update'))
                age=(now-last).total_seconds()
            except ValueError:
                last=None;age=None
            blocks=[]
            if not event_time_ok:blocks.append('EVENT_ID_OR_KICKOFF_MISMATCH')
            if not before_kickoff:blocks.append('NOT_PREMATCH')
            if last is None:blocks.append('NO_PROVIDER_MARKET_LAST_SEEN')
            else:
                if age < -60:blocks.append('MARKET_TIME_IN_FUTURE')
                if age > max_age_seconds:blocks.append('STALE_PROVIDER_LAST_SEEN')
                if last >= commence:blocks.append('MARKET_POST_KICKOFF')
            if source_mode!='LIVE_HTTPS':blocks.append('REPLAY_INPUT_NOT_LIVE')
            for market_label,side,point,price in sides:
                team = away if side=='Away' else home if side=='Home' else None
                if market_label=='Moneyline':selection=(team+' ML')
                elif market_label=='Spread':selection=f'{team} {point:+g}'
                else:selection=f'{side} {point:g}'
                row={
                 'game_key':key,'matchup':fixture['matchup'],
                 'kickoff_utc':fixture['kickoff_utc'],'kickoff_ct':fixture['kickoff_ct'],
                 'provider_event_id':event.get('id'),'market':market_label,'side':side,
                 'bet':selection,'handicap':point if market_label!='Moneyline' else '',
                 'odds_american':price,'bookmaker':'Bovada','provider':'The Odds API',
                 'provider_market_last_seen_utc':iso(last) if last else '',
                 'provider_last_seen_age_seconds':round(age,2) if age is not None else '',
                 'local_received_utc':iso(now),'provenance':source_mode,
                 'quote_status':'ACCEPTED_FOR_RESEARCH' if not blocks else 'QUARANTINED',
                 'block_reasons':';'.join(blocks),
                 'timestamp_semantics':'PROVIDER_LAST_SAW_BOVADA_MARKET_NOT_BOVADA_SIGNED',
                 'original_tier':'NOT_ASSIGNED_NEW_WEEK',
                 'staking_authorization':'NO'
                }
                out.append(row)
            audits.append([key,event.get('id'),
                           'MARKET_RESEARCH_ELIGIBLE' if not blocks else 'MARKET_BLOCKED',
                           mk+':'+(';'.join(blocks) if blocks else 'fresh provider last-seen')])
            for reason in blocks:reasons[reason]+=1
        for mk in ('h2h','spreads','totals'):
            if mk not in mset:
                audits.append([key,event.get('id'),'MISSING_MARKET',mk])
                reasons['MISSING_MARKET']+=1
    all_keys={r['game_key'] for r in out}
    all_contracts={(r['game_key'],r['market'],r['side']) for r in out}
    expected_keys={v['game_key'] for v in registry.values()}
    missing=sorted(expected_keys-all_keys)
    complete=(len(out)==96 and len(all_contracts)==96 and len(all_keys)==16 and
              not missing and not reasons and all(r['quote_status']=='ACCEPTED_FOR_RESEARCH' for r in out))
    status='RESEARCH_CAPTURE_READY_NO_BET_AUTHORIZATION' if complete else 'BLOCKED_PARTIAL_OR_UNVERIFIED'
    summary={
      'source_mode':source_mode,'provider':'The Odds API', 'bookmaker':'Bovada',
      'source_timestamp_semantics':'MARKET_LAST_SEEN_BY_AGGREGATOR',
      'utc_received':iso(now),'events_in_response':len(payload),
      'week12_events_matched':len(seen),'eligible_week12_games':16,
      'normalized_quotes':len(out),'expected_quotes':96,
      'distinct_contracts':len(all_contracts),'quarantined_quotes':sum(r['quote_status']=='QUARANTINED' for r in out),
      'unmatched_week12_events':missing,'reasons':dict(reasons),
      'release_status':status,'staking_authorization':'NO',
      'allow_production_model_pnl':False,
      'quote_feed_provenance_only':source_mode=='LIVE_HTTPS',
      'source_cannot_supply_bookmaker_signed_timestamps':True,
      'note':'Market last_update is aggregator last-seen. No original tier, calibrated updated model feature run, actual wager or settlement.'
    }
    return out,audits,summary

def write_csv(path,rows,headers=None):
    if not rows and headers is None:return
    hs=headers or list(rows[0].keys())
    with Path(path).open('w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=hs);wr.writeheader();wr.writerows(rows)

def fetch(key):
    if not key:raise ValueError('ODDS_API_KEY_REQUIRED; no credentials sent')
    qs=urlencode({'bookmakers':'bovada','markets':'h2h,spreads,totals',
                   'oddsFormat':'american','dateFormat':'iso',
                   'commenceTimeFrom':'2026-11-25T00:00:00Z',
                   'commenceTimeTo':'2026-12-02T23:59:59Z'})
    req=Request(API_ENDPOINT+'?'+qs,
                headers={'x-api-key':key,'Accept':'application/json','User-Agent':'NFL-Research-Snapshot/1.0'})
    # Don't log headers, key, or raw HTTP error body (may include personal info).
    with urlopen(req,timeout=15) as response:return json.loads(response.read(10_000_000).decode('utf-8'))

def emit_scoring_input(quotes, registry, target):
    """The existing Phase Y research scorer's 96-row input schema; no Tier A inference."""
    if len(quotes)!=96 or any(q['quote_status']!='ACCEPTED_FOR_RESEARCH' for q in quotes):
        raise ValueError('RESEARCH_SCORER_INPUT_BLOCKED: NOT_COMPLETE_FRESH_96')
    data=[]
    for q in sorted(quotes,key=lambda r:(r['kickoff_utc'],r['game_key'],r['market'],r['side'])):
        data.append({
          'game_key':q['game_key'],'event_id':q['provider_event_id'],
          'matchup':q['matchup'],'tip_ct':q['kickoff_ct'],
          'bet':q['bet'],'market':q['market'],'side':q['side'],
          'line':str(q['handicap']),'odds':str(q['odds_american']),
          'model':'CHAMPION','original_tier':'NOT_ASSIGNED_NEW_WEEK',
          'bookmaker':'Bovada','book_quote_utc':q['provider_market_last_seen_utc'],
          'quote_date_ct':'Provider last seen '+q['provider_market_last_seen_utc'],
          'forecast_freeze_utc':'2026-11-24T13:23:00Z',
          'source_url':API_ENDPOINT,'day':q['kickoff_ct'][:10]})
    write_csv(target,data)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--fetch',action='store_true',help='Use x-api-key header from ODDS_API_KEY environment variable')
    group.add_argument('--input-json',type=Path,help='Offline replay, explicitly never a live source')
    p.add_argument('--registry-csv',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--max-age-seconds',type=int,default=600)
    p.add_argument('--reference-utc',type=str,help='Only for offline/replay testing')
    args=p.parse_args(argv)
    if args.fetch and args.reference_utc:
        p.error('--reference-utc is not allowed with live --fetch')
    if args.reference_utc and not args.input_json:
        p.error('--reference-utc requires --input-json')
    now=parse_dt(args.reference_utc) if args.reference_utc else dt.datetime.now(dt.timezone.utc)
    outdir=args.out;outdir.mkdir(parents=True,exist_ok=True)
    key=os.getenv('ODDS_API_KEY','') if args.fetch else ''
    try:
        if args.fetch:
            payload=fetch(key);mode='LIVE_HTTPS'
        else:
            payload=json.loads(args.input_json.read_text(encoding='utf-8'));mode='REPLAY_NOT_LIVE'
        registry=load_registry(args.registry_csv)
        out,audits,summary=normalize(payload,registry,now=now,
                                     source_mode=mode,max_age_seconds=args.max_age_seconds)
        summary['response_sha256']=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
        write_csv(outdir/'normalized_bovada_quotes.csv',out,headers=[
            'game_key','matchup','kickoff_utc','kickoff_ct','provider_event_id',
            'market','side','bet','handicap','odds_american','bookmaker',
            'provider','provider_market_last_seen_utc','provider_last_seen_age_seconds',
            'local_received_utc','provenance','quote_status','block_reasons',
            'timestamp_semantics','original_tier','staking_authorization'])
        with (outdir/'market_qa.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.writer(f);w.writerow(['Game Key','Event ID','Status','Detail']);w.writerows(audits)
        if summary['release_status']=='RESEARCH_CAPTURE_READY_NO_BET_AUTHORIZATION' and mode=='LIVE_HTTPS':
            emit_scoring_input(out,registry,outdir/'phase_y_research_scoring_input.csv')
        (outdir/'provider_capture_manifest.json').write_text(json.dumps(summary,indent=2)+'\n')
        print(json.dumps(summary,indent=2))
        return 0 if summary['release_status']=='RESEARCH_CAPTURE_READY_NO_BET_AUTHORIZATION' else 2
    except Exception as e:
        # No provider API key or data printed on errors.
        print('CAPTURE_BLOCKED:',type(e).__name__,str(e).split('\n')[0][:170],file=sys.stderr)
        return 3

if __name__=='__main__':raise SystemExit(main())
