"""Read-only December14 original model/quote source integrity and coverage.

Accept an explicit byte whitelist. Never reads context/accounts or runs scorers.
"""
import csv
import io
import json
import hashlib
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo

MANIFEST='355aaf03b6cbff599c7044fbbe8a179307338d8d4e782db9f54fe08d699e39a6'
REQUIRED={'run_manifest.json','capture_manifest.json','0001.meta.json','0001.body',
          '0002.meta.json','0002.body','forecasts.csv','forecasts_r3.csv',
          'features_r3.csv','features_r4.csv','capture_quotes.csv','history.csv'}


def sha(raw): return hashlib.sha256(raw).hexdigest()
def table(raw): return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
def clock(value):
    t=datetime.fromisoformat(value.replace('Z','+00:00'))
    if t.tzinfo is None or t.utcoffset() is None: raise ValueError('Naive timestamp')
    return t
def number(value):
    if value is None or str(value).strip()=='': return None
    return float(value)
def odds(value): return 100. if str(value).upper()=='EVEN' else float(value)


def audit(files):
    if set(files)!=REQUIRED: raise ValueError('Source whitelist mismatch')
    if sha(files['run_manifest.json'])!=MANIFEST: raise ValueError('Original run manifest mismatch')
    m=json.loads(files['run_manifest.json']);cap=json.loads(files['capture_manifest.json'])
    if m['slate_date']!='2026-12-14' or m['run_id']!='20261214T130253Z': raise ValueError('Wrong original run')
    expected={'forecasts.csv':m['outputs']['forecasts_sha256'],
              'forecasts_r3.csv':m['r3_evidence']['forecasts_sha256'],
              'features_r3.csv':m['model_inputs']['R3']['sha256'],
              'features_r4.csv':m['model_inputs']['R4']['sha256'],
              'history.csv':m['inputs']['history']['sha256'],
              'capture_quotes.csv':m['inputs']['capture_quotes_csv']['sha256']}
    for name,pin in expected.items():
        if sha(files[name])!=pin: raise ValueError('Pinned input mismatch: '+name)
    receipts={}
    for seq in ('0001','0002'):
        meta=json.loads(files[seq+'.meta.json']);body=files[seq+'.body']
        if sha(body)!=meta['body_sha256'] or len(body)!=meta['body_bytes']: raise ValueError('Raw receipt mismatch')
        if clock(meta['server_date_utc'])-timedelta(seconds=meta['cdn_age_seconds'])!=clock(meta['snapshot_as_of_utc']):
            raise ValueError('Snapshot/CDN timestamp mismatch')
        receipts[seq]=meta
    meta=receipts['0002']
    if meta['outcome']!='OK' or meta['http_status']!=200 or meta['run_id']!=cap['run_id']:
        raise ValueError('Selected receipt not accepted')
    if receipts['0001']['outcome']!='STALE': raise ValueError('Stale diagnostic receipt changed')
    raw_index={};starts={}
    for category in json.loads(files['0002.body']):
        for event in category['events']:
            eid=str(event['id']);starts[eid]=datetime.fromtimestamp(event['startTime']/1000,tz=timezone.utc)
            for group in event['displayGroups']:
                for market in group['markets']:
                    if market['period']['description']!='Game': continue
                    for outcome in market['outcomes']:
                        price=outcome['price'];key=(eid,str(market['id']),str(outcome['id']),str(price['id']))
                        if key in raw_index: raise ValueError('Duplicate raw contract identity')
                        raw_index[key]=(number(price.get('handicap')),odds(price['american']))
    quotes=table(files['capture_quotes.csv']);selected=[];excluded=0
    for q in quotes:
        if str(clock(q['start_utc']).astimezone(ZoneInfo('America/Chicago')).date())!=m['slate_date']:
            excluded+=1;continue
        if q['quote_status']!='OFFERED_PREGAME' or q['source_attempt_id']!=meta['attempt_id']:
            raise ValueError('Selected quote source/status mismatch')
        key=tuple(q[k] for k in ('event_id','market_id','outcome_id','price_id'))
        if key not in raw_index: raise ValueError('Missing original raw quote identity')
        if raw_index[key]!=(number(q['line']),odds(q['odds_american'])): raise ValueError('Original raw quote price/line mismatch')
        if clock(q['start_utc'])!=starts[q['event_id']]: raise ValueError('Raw event start mismatch')
        if clock(q['snapshot_as_of_utc'])!=clock(meta['snapshot_as_of_utc']): raise ValueError('Quote snapshot mismatch')
        selected.append(q)
    forecast={};features={};candidates=[]
    for model,name in [('r4','forecasts.csv'),('r3','forecasts_r3.csv')]:
        rr=table(files[name]);index={}
        for r in rr:
            key=(r['Date'],r['Away'],r['Home']);index.setdefault(key,[]).append(r)
        forecast[model]=index
        fr=table(files['features_'+model+'.csv'])
        features[model]={(r['Date'],r['Away'],r['Home']):r for r in fr}
        if len(features[model])!=len(fr): raise ValueError('Duplicate model feature identity')
    keys=set(forecast['r3'])&set(forecast['r4'])
    if len(keys)!=11 or any(set(forecast[x])!=keys or set(features[x])!=keys for x in ('r3','r4')):
        raise ValueError('Unexpected paired game population')
    history=table(files['history.csv']);last=max(r['date'] for r in history)
    if last!=m['inputs']['history']['last_date'] or last>=m['slate_date']: raise ValueError('History cutoff mismatch')
    if len({r['game_key'] for r in history})!=len(history): raise ValueError('Duplicate history key')
    season={r['season'] for r in history if r['date']==last}
    if len(season)!=1: raise ValueError('Ambiguous current season')
    season=next(iter(season));times={};minimum=[]
    for key in sorted(keys):
        rows=forecast['r4'][key];game=rows[0]['Game'];qq=[q for q in selected if q['description']==game]
        if len(qq)!=6 or len({q['event_id'] for q in qq})!=1: raise ValueError('Incomplete or ambiguous full-board game')
        if len({(q['market'],q['side']) for q in qq})!=6: raise ValueError('Repeated market-side contract')
        start=clock(qq[0]['start_utc']);modeltimes={}
        for model in ('r3','r4'):
            if len(forecast[model][key])!=3: raise ValueError('Unexpected forecast market-row count')
            tt={clock(r['Frozen_UTC']) for r in forecast[model][key]}
            if len(tt)!=1: raise ValueError('Inconsistent model timestamp')
            scored=next(iter(tt));modeltimes[model]=scored.isoformat();times.setdefault(model,[]).append(scored)
            if not clock(meta['snapshot_as_of_utc'])<=clock(meta['received_utc'])<=clock(m['started_utc'])<=scored<start:
                raise ValueError('Recorded pregame ordering failure')
            if len([c for c in features[model][key] if c.startswith('f_')])!=28: raise ValueError('Feature coverage mismatch')
        counts=[sum(r['season']==season and team in (r['away'],r['home']) for r in history) for team in key[1:]]
        minimum.extend(counts)
        candidates.append({'candidate_sha256':sha(json.dumps(key,separators=(',',':')).encode()),'game_date':key[0],
            'event_id':qq[0]['event_id'],'start_utc':start.isoformat(),'model_frozen_utc':modeltimes,
            'prior_current_season_team_games':counts})
    return {'evidence_class':'ORIGINAL_DEC14_SOURCE_AND_LOCAL_CHRONOLOGY_AUDIT','run_id':m['run_id'],
            'source_sha256':{n:sha(b) for n,b in sorted(files.items())},'paired_games':len(keys),
            'r3_forecast_rows':sum(map(len,forecast['r3'].values())),'r4_forecast_rows':sum(map(len,forecast['r4'].values())),
            'model_feature_rows':{x:len(features[x]) for x in features},'history_rows':len(history),'history_last':last,
            'all_capture_rows':len(quotes),'slate_offered_quotes_verified':len(selected),'out_of_slate_quote_rows_excluded':excluded,
            'raw_selected_events':len(starts),'selected_raw_attempt_id':meta['attempt_id'],
            'selected_raw_body_sha256':meta['body_sha256'],'quote_snapshot_utc':meta['snapshot_as_of_utc'],
            'receipt_received_utc':meta['received_utc'],'selected_cdn_age_seconds':meta['cdn_age_seconds'],
            'rejected_first_attempt':{'status':receipts['0001']['outcome'],'cdn_age_seconds':receipts['0001']['cdn_age_seconds']},
            'run_started_utc':m['started_utc'],'recorded_finished_equals_started':m['finished_utc']==m['started_utc'],
            'forecast_timestamp_after_recorded_finished_games':sum(any(clock(v)>clock(m['finished_utc']) for v in c['model_frozen_utc'].values()) for c in candidates),
            'minimum_prior_team_games':min(minimum),'maximum_prior_team_games':max(minimum),'candidates':candidates,
            'recorded_release_ids':m['releases'],'r3_recorded_status':m['r3_evidence']['status'],
            'wrapper_recorded_status':m['validation_status'],'source_code_commit':m['code_commit'],
            'feature_parameter_reconstruction_run':False,'new_error_return_evaluation_games':0,'new_certified_oos_games':0,
            'passed':True,'limitations':['Local timestamps and saved hashes do not independently authenticate clocks',
                'Finished time is fixed to start; later Frozen_UTC is retained as recorded scorer evidence',
                'Original fit/selection provenance unresolved; no untouched OOS claim']}


def validate(files):
    r=audit(files)
    if r!=audit(files): raise AssertionError('Nonrepeatable source audit')
    rejected=0
    for name in ('0002.body','forecasts.csv','history.csv'):
        bad=dict(files);bad[name]+=b'changed'
        try: audit(bad)
        except ValueError: rejected+=1
        else: raise AssertionError('Altered source accepted')
    try: clock('2026-12-14T13:02:37')
    except ValueError: rejected+=1
    else: raise AssertionError('Naive time accepted')
    if odds('EVEN')!=100 or number('') is not None: raise AssertionError('Price/line parser test')
    r['tests']={'repeatability':True,'negative_rejections':rejected,'analytic_price_line_checks':2}
    return r
