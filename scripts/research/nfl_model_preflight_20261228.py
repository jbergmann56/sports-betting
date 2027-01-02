"""Read-only NFL model evidence. No outcomes, account sources or allocation fields."""
from collections import Counter
from datetime import datetime
from decimal import Decimal
import csv
import hashlib
import json
import sqlite3

DB = 'cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056'
PAIRS = [('NFL_REV2_CAL_20261024', 'NFL_W8_FULL_SLOPE_20261026'),
         ('NFL_REV2_CAL_SLATE_20261208', 'NFL_W8_FULL_SLOPE_SLATE_20261208')]
NAMES = ('manifest_model_only.json','betsheet_v1_model_only.csv','inputs/board_capture.csv',
         'inputs/nfelo_games.csv','inputs/nfelo_source.json','features_slate_boundary.csv',
         'features_frozen_asof_fallback.csv')
LIVE = " FROM md_model_runs r WHERE sport='NFL' AND run_kind='LIVE'"
dt = datetime.fromisoformat


def require(ok):
    if not ok:
        raise ValueError('Evidence mismatch')


def digest_file(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def extract(db, run_id, name):
    require(name in NAMES)
    pin, size, chunks = db.execute("""SELECT i.source_sha256,s.bytes,s.chunk_count
      FROM md_run_inputs i JOIN md_source_files s ON i.source_sha256=s.sha256
      WHERE i.run_id=? AND i.stage_path=? AND s.sensitivity='MODEL_INTERNAL'""",
      (run_id,name)).fetchone()
    blocks = list(db.execute("SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no",(pin,)))
    raw = b''.join(x[0] for x in blocks)
    require(len(blocks)==chunks and len(raw)==size and hashlib.sha256(raw).hexdigest()==pin)
    return raw


def rows(b):
    return list(csv.DictReader(b.decode('utf-8-sig').splitlines()))


def key(r, board=False):
    return (r['event_id'],r['market'],r['side'], Decimal(r['line']) if r['line'] else None,
            Decimal(r['odds_american' if board else 'american_odds']),
            'BOVADA:'+r['price_id'] if board else r['quote_id'],
            dt(r['snapshot_as_of_utc' if board else 'quote_as_of_utc']),
            dt(r['start_utc' if board else 'start_time_utc']))


def full(g):
    if g['probability_basis']!='UNCONDITIONAL' or any(not g[k] for k in ('p_win','p_loss','p_push')):
        return False
    a = [float(g[k]) for k in ('p_win','p_loss','p_push')]
    return all(0<=v<=1 for v in a) and abs(sum(a)-1)<1e-8


def scan(path):
    require(digest_file(path)==DB)
    db = sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    db.execute('pragma query_only=1')
    runs = list(db.execute('SELECT run_id,input_cutoff_utc'+LIVE+' ORDER BY input_cutoff_utc,run_id'))
    overview = Counter(live=len(runs))
    versions = [Counter(),Counter()]
    unique = set()
    unique_timed = set()
    by_date = {}
    lag = []
    earliest = [set(),set()]
    for rid, cutoff in runs:
        pins = {x[0] for x in db.execute('SELECT stage_path FROM md_run_inputs WHERE run_id=?',(rid,))}
        overview['nfelo'] += NAMES[3] in pins
        overview['score_links'] += db.execute('SELECT count(*) FROM md_run_score_links WHERE run_id=?',(rid,)).fetchone()[0]
        if NAMES[1] not in pins:
            continue
        files = {name:extract(db,rid,name) for name in NAMES}
        overview['pins'] += len(files)
        m = json.loads(files[NAMES[0]])
        require('NFL_LIVE_MO_'+m['run_id']+'_2026-W16'==rid and m['sport']=='NFL' and m['pipeline']=='gambling.pipeline.nfl/5')
        overview[m['validation_status']] += 1
        nf=json.loads(files[NAMES[4]])
        overview['nfelo_sha']+=nf['sha256']==hashlib.sha256(files[NAMES[3]]).hexdigest()
        lag.append((dt(nf['retrieved_utc'])-dt(cutoff)).total_seconds())
        overview['nfelo_by_cutoff']+=dt(nf['retrieved_utc'])<=dt(cutoff)
        overview['nfelo_by_start']+=dt(nf['retrieved_utc'])<=dt(m['started_utc'])
        for i in (5,6):
            features=rows(files[NAMES[i]])
            overview['prior_week_feature_files'] += bool(features) and all(
                int(f['through_week'])<int(f['scoring_week']) for f in features)
        board = rows(files[NAMES[2]])
        stored = rows(files[NAMES[1]])
        q = {key(g,True):g for g in board}
        require(len(q)==len(board))
        overview['board']+=len(q)
        overview['rows']+=len(stored)
        require(len(stored)==4*len(q) and all(x['run_id']==m['run_id'] for x in stored))
        unique.update(k[0] for k in q)
        by_date[cutoff[:10]]=len(q)
        for i, releases in enumerate(PAIRS):
            groups=[{key(g):g for g in stored if g['model_release_id']==v} for v in releases]
            require(groups[0].keys()==groups[1].keys()==q.keys())
            c=versions[i]
            for k, quote in q.items():
                a,b = [v[k] for v in groups]
                c['matched']+=1
                require(a['nfl_feature_cutoff']==b['nfl_feature_cutoff'])
                t1,t2 = dt(a['score_as_of_utc']),dt(b['score_as_of_utc'])
                ok=(quote['live']=='0' and quote['physical_game']=='1' and quote['quote_status']=='OFFERED_PREGAME'
                    and k[6]<=dt(cutoff)<=t1==t2<=dt(m['finished_utc'])<k[7])
                c['time']+=ok
                if ok:
                    unique_timed.add(k[0])
                c['champ_basis']+=bool(a['probability_basis'])
                c['slope_basis']+=bool(b['probability_basis'])
                c['both_numeric']+=all(g['p_win'] or g['p_win_given_decisive'] for g in (a,b))
                if ok and k[:3] not in earliest[i]:
                    earliest[i].add(k[:3])
                    c['first_champ_full']+=full(a)
                    c['first_slope_full']+=full(b)
                c['champ_full']+=full(a)
                c['slope_full']+=full(b)
                c['both_full']+=full(a) and full(b)
                c['both_basis']+=bool(a['probability_basis'] and b['probability_basis'])
                c['timed_full']+=ok and full(a) and full(b)
    db.close()
    require(digest_file(path)==DB)
    require(earliest[0]==earliest[1])
    return dict(first_keys=len(earliest[0]),nfelo_lag=[min(lag),max(lag)],start=runs[0][1],end=runs[-1][1],events=len(unique),timed_events=len(unique_timed),
                by_date=by_date,overview=dict(overview),comparisons=list(map(dict,versions)))
