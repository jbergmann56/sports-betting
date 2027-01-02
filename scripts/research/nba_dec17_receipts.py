"""Read-only December 17 archive verification. No outcomes or account reads."""
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import sqlite3
import nba_dec15_first_receipt as first

BODY = "09d1e9dfb01f984485797ec9801e737e0e1a0e6983c89d31d0626929c05f3284"
HISTORY = "inputs/nba_history_through_2026-12-16.csv"
FILES = tuple(HISTORY if x==first.HISTORY else x for x in first.FILES)


def index(records, fields):
    result = {tuple(r[k] for k in fields):r for r in records}
    first.require(len(result)==len(records))
    return result


def provenance(provenance, run, name):
    first.require(provenance==f"NBA live run {run}: {name}")


def verify(path, copies, body_path, metadata_path):
    with path.open("rb") as stream:
        first.require(hashlib.file_digest(stream,"sha256").hexdigest()==first.SNAPSHOT)
    db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    db.row_factory = sqlite3.Row
    db.execute("pragma query_only=on")
    run = None
    for candidate in db.execute("""select run_id,input_cutoff_utc,created_utc from md_model_runs
       where sport='NBA' and run_kind='LIVE' and input_cutoff_utc>='2026-12-17'
       order by input_cutoff_utc,run_id"""):
        pin = db.execute("select source_sha256 from md_run_inputs where run_id=? and stage_path='manifest.json'",
                         (candidate['run_id'],)).fetchone()[0]
        raw = b"".join(x[0] for x in db.execute(
            "select data from md_source_file_chunks where sha256=? order by chunk_no",(pin,)))
        first.compare(raw,pin,len(raw))
        if json.loads(raw)['slate_date']=='2026-12-17':
            run = candidate
            break
    first.require(run is not None and len(copies)==2 and copies[0].resolve()!=copies[1].resolve())
    data, stamps = {}, {}
    for name in FILES:
        pin, = list(db.execute("""select sha256,bytes,registered_utc,provenance,chunk_count
            from md_run_inputs join md_source_files on source_sha256=sha256
            where run_id=? and stage_path=?""",(run['run_id'],name)))
        parts = list(db.execute("select data from md_source_file_chunks where sha256=? order by chunk_no",
                                (pin['sha256'],)))
        first.require(len(parts)==pin['chunk_count'])
        raw = b"".join(p[0] for p in parts)
        first.compare(raw,pin['sha256'],pin['bytes'])
        provenance(pin['provenance'],run['run_id'],name)
        for copy in copies:
            first.require((copy/name).read_bytes()==raw)
        data[name],stamps[name] = raw,first.clock(pin['registered_utc'])
    archive = json.loads(data['run_archive.json'])
    for name in FILES[1:]:
        entry, = [r for r in archive['files'] if r['path']==name]
        first.compare(data[name],entry['sha256'],entry['bytes'])
    manifest = json.loads(data['manifest.json'])
    first.require(manifest['run_id']=='20261217T182236Z' and manifest['slate_date']=='2026-12-17')
    first.require(manifest['code_commit']=='895bb76ae4a3e09e01b4620641457542437c1560')
    history = first.rows(data[HISTORY])
    first.require(len(index(history,['game_key']))==10620 and max(g['date'] for g in history)=='2026-12-16')
    feat = [index(first.rows(data[k]),['Date','Away','Home'])
            for k in ['features_r3.csv','features_r4.csv']]
    first.require(feat[0].keys()==feat[1].keys() and len(feat[0])==3)
    games = {r['Game'] for r in feat[0].values()}
    quotes = [r for r in first.rows(data[first.QUOTES]) if r['sport']=='NBA'
              and r['description'] in games and r['physical_game']=='1' and r['live']=='0']
    first.require(len(quotes)==18)
    attempt, = {q['source_attempt_id'] for q in quotes}
    receipt = db.execute("select * from fetch_attempts where attempt_id=? and sport='NBA'",(attempt,)).fetchone()
    meta = json.loads(metadata_path.read_bytes())
    fields = ("attempt_id","run_id","http_status","body_bytes","body_sha256","received_utc",
              "requested_utc","snapshot_as_of_utc","body_file","url")
    first.require(all(meta[k]==receipt[k] for k in fields))
    first.require(receipt['run_id']=='20261217T182231Z_97d708' and receipt['body_sha256']==BODY
                  and receipt['http_status']==200 and body_path.name==receipt['body_file'])
    body = body_path.read_bytes()
    first.compare(body,BODY,receipt['body_bytes'])
    events = index([e for block in json.loads(body) for e in block['events']],['id'])
    snapshot,received,start = map(first.clock,(meta['snapshot_as_of_utc'],meta['received_utc'],manifest['started_utc']))
    first.require(first.clock(run['input_cutoff_utc'])==snapshot<=received<=start)
    first.require(first.clock(meta['requested_utc'])<=received)
    first.require(start==first.clock(manifest['finished_utc'])==first.clock(archive['sealed_utc']))
    tips = {}
    for q in quotes:
        e = events[q['event_id'],]
        tip = datetime.fromtimestamp(e['startTime']/1000,timezone.utc)
        first.require(not e['live'] and e['description']==q['description']
                      and first.clock(q['start_utc'])==tip and first.clock(q['snapshot_as_of_utc'])==snapshot)
        tips[q['description']]=tip
        m, = [m for dg in e['displayGroups'] for m in dg['markets'] if str(m['id'])==q['market_id']]
        o, = [o for o in m['outcomes'] if str(o['id'])==q['outcome_id']]
        p = o['price']
        first.require(m['status']==o['status']=='O' and m['period']['abbreviation']=='G'
            and o['type']==dict(Home='H',Away='A',Over='O',Under='U')[q['side']]
            and str(p['id'])==q['price_id'] and Decimal('100' if p['american']=='EVEN' else p['american'])==Decimal(q['odds_american']))
        first.require(Decimal(p['decimal'])==Decimal(q['odds_decimal']))
        if p['american']=='EVEN':
            first.require(Decimal(p['decimal'])==Decimal('2.0'))
        if q['market']=='Moneyline':
            first.require(not q['line'] and 'handicap' not in p)
        else:
            first.require(Decimal(p['handicap'])==Decimal(q['line']))
    first.require(len(tips)==3)
    for name in games:
        first.require({(q['market'],q['side']) for q in quotes if q['description']==name}
            =={('Moneyline','Home'),('Moneyline','Away'),('Spread','Home'),('Spread','Away'),
               ('Total','Under'),('Total','Over')})
    results = {}
    for label,key,release in [('R3','forecasts_r3.csv','NBA_AUTHORITATIVE_R3_20261029'),
                              ('R4','forecasts.csv','NBA_PREVIOUS_PRODUCTION_R4_20261030')]:
        forecasts = index(first.rows(data[key]),['Date','Away','Home','Market'])
        first.require(len(forecasts)==9)
        for identity,row in feat[0].items():
            selected = [forecasts[(*identity,m)] for m in ('Spread','Moneyline','Total')]
            first.require(all(r['Date']=='2026-12-17' and r['Game']==row['Game'] and r['Release']==release
                           for r in selected))
            freeze, = {first.clock(r['Frozen_UTC']) for r in selected}
            first.timing(received,start,freeze,stamps[key],tips[row['Game']])
        first.require(stamps[key]<=stamps['run_archive.json']<=first.clock(run['created_utc']))
        results[label] = dict(freeze=freeze.isoformat(),registered=stamps[key].isoformat(),
            lag=(stamps[key]-freeze).total_seconds(),minimum_pretip_seconds=(min(tips.values())-stamps[key]).total_seconds())
    count = first.negative_controls(body,BODY,received,start,freeze,stamps[key],min(tips.values()))
    try:
        provenance('NBA live run other: '+key,run['run_id'],key)
    except ValueError:
        count += 1
    else:
        raise AssertionError('foreign first-source provenance accepted')
    db.close()
    return dict(games=3,forecasts_per_release=9,contracts=18,archive_comparisons=16,seal_entries=7,
        body_bytes=len(body),history_n=len(history),last_history='2026-12-16',received=received.isoformat(),
        start=start.isoformat(),snapshot=snapshot.isoformat(),earliest_tip=min(tips.values()).isoformat(),
        forecasts=results,negative_tests=count,new_evaluations=0)


def verify_recent_history(path, history_path):
    db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    db.execute("pragma query_only=on")
    history = first.rows(history_path.read_bytes())
    recent = [g for g in history if g['date']>='2026-12-01']
    first.require(len(recent)==93 and all(g['source'].startswith('ESPN_SCOREBOARD:') for g in recent))
    groups = {}
    for g in recent:
        groups.setdefault(g['source'].split(':',1)[1],[]).append(g)
    earliest, latest, bytes_total = None, None, 0
    cutoff = first.clock('2026-12-17T18:22:36.862310+00:00')
    for ref, games in groups.items():
        capture, = list(db.execute("""select capture_id,retrieved_utc,body_sha256,bytes,body
            from espn_result_captures where capture_id like ?""",(ref+'%',)))
        cid, retrieved, digest, n, body = capture
        body = body.encode() if isinstance(body,str) else body
        first.compare(body,digest,n)
        first.require(hashlib.sha256(body+retrieved.encode()).hexdigest()==cid)
        t = first.clock(retrieved)
        first.require(t<cutoff)
        earliest = min(earliest,t) if earliest else t
        latest = max(latest,t) if latest else t
        bytes_total += n
        events = index(json.loads(body)['events'],['id'])
        for g in games:
            e = events[g['original_game_id'].removeprefix('ESPN-'),]
            first.require(e['status']['type']['completed'] is True)
            competition, = e['competitions']
            away, = [c for c in competition['competitors'] if c['homeAway']=='away']
            home, = [c for c in competition['competitors'] if c['homeAway']=='home']
            def team(name):
                return 'LA Clippers' if name=='Los Angeles Clippers' else name
            first.require(team(away['team']['displayName'])==team(g['away']) and
                          team(home['team']['displayName'])==team(g['home']))
            first.require(Decimal(away['score'])==Decimal(g['away_score']) and
                          Decimal(home['score'])==Decimal(g['home_score']))
            obs, = list(db.execute("""select game_date,completed,away_team,home_team,away_score,home_score
                from espn_result_observations where capture_id=? and espn_game_id=?""",
                (cid,g['original_game_id'].removeprefix('ESPN-'))))
            first.require(obs[0]==g['date'] and obs[1]==1 and team(obs[2])==team(g['away'])
                          and team(obs[3])==team(g['home']) and Decimal(obs[4])==Decimal(g['away_score'])
                          and Decimal(obs[5])==Decimal(g['home_score']))
    db.close()
    return dict(recent_history_games=len(recent),original_score_bodies=len(groups),body_bytes=bytes_total,
        earliest_observation=earliest.isoformat(),last_observation=latest.isoformat(),
        seconds_before_start=(cutoff-latest).total_seconds(),date_first='2026-12-01',date_last='2026-12-16')
