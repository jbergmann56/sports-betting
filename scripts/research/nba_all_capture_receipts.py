"""Complete preselected December capture audit. Read-only and no target outcomes."""
from pathlib import Path
import collections
import csv
import hashlib
import io
import json
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal
import nba_dec15_first_receipt as base


def num(x):
    return Decimal('100' if x=='EVEN' else x)


def run(snapshot, root):
    with snapshot.open('rb') as f:
        base.require(hashlib.file_digest(f,'sha256').hexdigest()==base.SNAPSHOT)
    db=sqlite3.connect(snapshot.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    db.row_factory=sqlite3.Row
    db.execute('pragma query_only=on')
    seen=set()
    cache={}
    totals=collections.Counter()
    results=[]
    early={'20261216T015112Z':(root/'private_hour/6',root/'private_hour'),
           '20261216T130314Z':(root/'private_cont/0',root/'private_cont'),
           '20261217T182236Z':(root/'private_17/0',root/'private_17')}
    for rec in db.execute("""select run_id,input_cutoff_utc,created_utc from md_model_runs
         where sport='NBA' and run_kind='LIVE' and input_cutoff_utc>='2026-12-15'
         order by input_cutoff_utc,run_id"""):
        pins=dict(db.execute('select stage_path,source_sha256 from md_run_inputs where run_id=?',(rec['run_id'],)))
        def raw(name):
            digest=pins[name]
            if digest not in cache:
                row=db.execute('select bytes,chunk_count from md_source_files where sha256=?',(digest,)).fetchone()
                parts=list(db.execute('select data from md_source_file_chunks where sha256=? order by chunk_no',(digest,)))
                base.require(len(parts)==row[1])
                body=b''.join(r[0] for r in parts)
                base.compare(body,digest,row[0])
                cache[digest]=body
            return cache[digest]
        manifest=json.loads(raw('manifest.json'))
        features=[base.rows(raw('features_'+n+'.csv')) for n in ('r3','r4')]
        keys=lambda row:(row['Date'],row['Away'],row['Home'])
        chosen=[]
        for row in features[0]:
            k=keys(row)
            if k in seen:
                continue
            seen.add(k)
            chosen.append(row)
        if not chosen:
            continue
        name=manifest['run_id']
        base.require(manifest['slate_date']>'2026-12-14')
        files_dir,body_dir=early.get(name,(root/'private_batch'/name,root/'private_batch'/name))
        archive=raw('run_archive.json')
        for file in ('run_archive.json','forecasts.csv','forecasts_r3.csv'):
            base.require((files_dir/file).read_bytes()==raw(file))
            totals['original_file_matches']+=1
        entries=json.loads(archive)['files']
        history,=[k for k in pins if k.startswith('inputs/nba_history_through_')]
        needed=('manifest.json','features_r3.csv','features_r4.csv','forecasts.csv','forecasts_r3.csv',
                'inputs/capture_quotes.csv',history)
        registrations={}
        start=base.clock(manifest["started_utc"])
        for file in (*needed,'run_archive.json'):
            body=raw(file)
            if file!='run_archive.json':
                e,=[e for e in entries if e['path']==file]
                base.compare(body,e['sha256'],e['bytes'])
                totals['seal_entries']+=1
            stamp,prov=db.execute('select registered_utc,provenance from md_source_files where sha256=?',(pins[file],)).fetchone()
            if prov!=f"NBA live run {rec['run_id']}: {file}":
                base.require(file in (history,"inputs/capture_quotes.csv") or file.startswith("features_"))
                origin=[x for x in db.execute("""select i.run_id,i.stage_path,m.created_utc from md_run_inputs i
                     join md_model_runs m using(run_id) where i.source_sha256=?""",(pins[file],))
                     if prov==f"NBA live run {x[0]}: {x[1]}" and base.clock(x[2])<=base.clock(rec["created_utc"])]
                base.require(bool(origin) and base.clock(stamp)<=base.clock(rec["created_utc"]))
                totals['verified_reused_inputs']+=1
            registrations[file]=base.clock(stamp)
        hist=base.rows(raw(history))
        last=max(r['date'] for r in hist)
        gap=(datetime.fromisoformat(manifest['slate_date'])-datetime.fromisoformat(last)).days
        base.require(len({r['game_key'] for r in hist})==len(hist) and 0<gap<=7)
        start=base.clock(manifest['started_utc'])
        forecasts=[base.rows(raw(k)) for k in ('forecasts_r3.csv','forecasts.csv')]
        captures=base.rows(raw('inputs/capture_quotes.csv'))
        bodies={}
        selected_times=[]
        for row in chosen:
            k=keys(row)
            other,=[g for g in features[1] if keys(g)==k]
            qs=[q for q in captures if q['sport']=='NBA' and q['description']==row['Game']
                and q['live']=='0' and q['physical_game']=='1']
            base.require(len(qs)==6 and {(q['market'],q['side']) for q in qs}==
                {('Moneyline','Away'),('Moneyline','Home'),('Spread','Away'),('Spread','Home'),
                 ('Total','Over'),('Total','Under')})
            tips=set()
            for q in qs:
                aid=q['source_attempt_id']
                if aid not in bodies:
                    receipt=db.execute("select * from fetch_attempts where attempt_id=? and sport='NBA'",(aid,)).fetchone()
                    rawbody=(body_dir/receipt['body_file']).read_bytes()
                    base.compare(rawbody,receipt['body_sha256'],receipt['body_bytes'])
                    meta=json.loads((body_dir/receipt['body_file'].replace('.body','.meta.json')).read_bytes())
                    for field in ('attempt_id','run_id','received_utc','requested_utc','snapshot_as_of_utc',
                                  'http_status','body_file','body_sha256','body_bytes','url'):
                        base.require(meta[field]==receipt[field])
                    base.require(receipt['http_status']==200)
                    events={str(e['id']):e for block in json.loads(rawbody) for e in block['events']}
                    bodies[aid]=(receipt,events)
                    totals['body_bytes']+=len(rawbody)
                    totals['original_bodies']+=1
                receipt,events=bodies[aid]
                e=events[q['event_id']]
                tip=datetime.fromtimestamp(e['startTime']/1000,timezone.utc)
                base.require(e['description']==row['Game'] and not e['live'] and base.clock(q['start_utc'])==tip)
                base.require(base.clock(q['snapshot_as_of_utc'])==base.clock(receipt['snapshot_as_of_utc'])
                             <=base.clock(receipt['received_utc'])<=start)
                mk,=[m for g in e['displayGroups'] for m in g['markets'] if str(m['id'])==q['market_id']]
                o,=[o for o in mk['outcomes'] if str(o['id'])==q['outcome_id']]
                p=o['price']
                base.require(mk['status']==o['status']=='O' and mk['period']['abbreviation']=='G')
                base.require(o['type']==dict(Home='H',Away='A',Over='O',Under='U')[q['side']]
                    and str(p['id'])==q['price_id'] and num(p['american'])==num(q['odds_american'])
                    and Decimal(p['decimal'])==Decimal(q['odds_decimal']))
                base.require((not q['line'] and 'handicap' not in p) if q['market']=='Moneyline'
                              else Decimal(q['line'])==Decimal(p['handicap']))
                tips.add(tip)
                totals['contracts']+=1
            tip,=tips
            lags=[]
            for fs,feature,file,release in zip(forecasts,(row,other),('forecasts_r3.csv','forecasts.csv'),
                  ('NBA_AUTHORITATIVE_R3_20261029','NBA_PREVIOUS_PRODUCTION_R4_20261030'),strict=True):
                fs=[g for g in fs if keys(g)==k]
                base.require(len(fs)==3 and {g['Market'] for g in fs}=={'Spread','Moneyline','Total'}
                    and all(g['Release']==release and g['Game']==row['Game'] for g in [feature,*fs]))
                freeze,={base.clock(g['Frozen_UTC']) for g in fs}
                base.require(start<=freeze<=registrations[file]<=registrations['run_archive.json']
                             <=base.clock(rec['created_utc'])<tip)
                lags.append((registrations[file]-freeze).total_seconds())
            selected_times.append((tip-max(registrations.values())).total_seconds())
            totals['games']+=1
        results.append(dict(run=name,date=manifest['slate_date'],games=len(chosen),
            bodies=len(bodies),history_last=last,history_age_days=gap,
            minimum_pretip_seconds=min(selected_times)))
    db.close()
    base.require(totals['games']==93 and len(results)==16)
    return dict(totals=dict(totals),runs=results,certified=0,new_evaluations=0)
