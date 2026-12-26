"""Read-only NBA saved-run metadata inventory with a model-input whitelist."""
import collections
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import sqlite3

DATABASE='0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f'
FILES={'forecasts.csv','forecasts_r3.csv','features_r3.csv','features_r4.csv','manifest.json'}
HISTORY=re.compile(r'^inputs/nba_history_through_\d{4}-\d{2}-\d{2}\.csv$')


def sha(raw): return hashlib.sha256(raw).hexdigest()


def parse_time(value):
    t=datetime.fromisoformat(value.replace('Z','+00:00'))
    if t.tzinfo is None or t.utcoffset() is None: raise ValueError('Naive metadata time')
    return t.astimezone(timezone.utc)


def allowed(path): return path in FILES or bool(HISTORY.fullmatch(path))


def audit(database):
    p=Path(database)
    if sha(p.read_bytes())!=DATABASE: raise ValueError('Private snapshot fingerprint mismatch')
    con=sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True);con.row_factory=sqlite3.Row
    con.execute('PRAGMA query_only=ON')
    inventory=[];source_cache={}
    try:
        rows=con.execute("SELECT run_id,run_kind,input_cutoff_utc,created_utc FROM md_model_runs WHERE sport='NBA' ORDER BY input_cutoff_utc,run_id").fetchall()
        if len({r['run_id'] for r in rows})!=len(rows): raise ValueError('Duplicate model run')
        for r in rows:
            cutoff=parse_time(r['input_cutoff_utc']);created=parse_time(r['created_utc'])
            # Context, account, ticket, betsheet and environment paths are outside the query.
            inputs=con.execute("SELECT stage_path,source_sha256 FROM md_run_inputs WHERE run_id=? AND "
                "(stage_path IN ('forecasts.csv','forecasts_r3.csv','features_r3.csv','features_r4.csv','manifest.json') "
                "OR stage_path LIKE 'inputs/nba_history_through_%.csv') ORDER BY stage_path",(r['run_id'],)).fetchall()
            bypath={};retained={}
            for item in inputs:
                name,pin=item['stage_path'],item['source_sha256']
                if not allowed(name): raise ValueError('Input outside model whitelist')
                if name in bypath or not re.fullmatch('[0-9a-f]{64}',pin): raise ValueError('Ambiguous path or invalid source hash')
                bypath[name]=pin
                if pin not in source_cache:
                    meta=con.execute('SELECT bytes,chunk_count FROM md_source_files WHERE sha256=?',(pin,)).fetchall()
                    chunks=con.execute('SELECT count(*),sum(length(data)),min(chunk_no),max(chunk_no) FROM md_source_file_chunks WHERE sha256=?',(pin,)).fetchone()
                    ok=(len(meta)==1 and chunks[0]==meta[0]['chunk_count'] and chunks[1]==meta[0]['bytes'] and chunks[0]>0)
                    source_cache[pin]={'registered_source_rows':len(meta),'stored_chunks':chunks[0],
                                       'stored_bytes':chunks[1],'chunk_count_and_bytes_match':ok}
                retained[name]=source_cache[pin]
            histories=[name for name in bypath if HISTORY.fullmatch(name)]
            paired=all(n in bypath for n in ('forecasts.csv','forecasts_r3.csv','features_r3.csv','features_r4.csv'))
            inventory.append({'run_id':r['run_id'],'recorded_kind':r['run_kind'],
                'input_cutoff_utc':cutoff.isoformat(),'registered_utc':created.isoformat(),
                'registration_lag_seconds':(created-cutoff).total_seconds(),
                'recorded_cutoff_before_2026_11_22':cutoff<parse_time('2026-11-22T00:00:00Z'),
                'paired_forecast_feature_references':paired,'history_reference_count':len(histories),
                'source_sha256':bypath,'source_retention':retained,
                'all_whitelisted_references_retained':all(x['chunk_count_and_bytes_match'] for x in retained.values())})
    finally: con.close()
    if not inventory: raise ValueError('Empty NBA run catalog')
    if sha(p.read_bytes())!=DATABASE: raise ValueError('Snapshot changed')
    return {'evidence_class':'NBA_SAVED_MODEL_RUN_METADATA_DISCOVERY_ONLY','database_sha256':DATABASE,
        'nba_runs':len(inventory),'recorded_kind_counts':dict(collections.Counter(r['recorded_kind'] for r in inventory)),
        'recorded_cutoff_first':min(r['input_cutoff_utc'] for r in inventory),
        'recorded_cutoff_last':max(r['input_cutoff_utc'] for r in inventory),
        'registered_first':min(r['registered_utc'] for r in inventory),'registered_last':max(r['registered_utc'] for r in inventory),
        'cutoff_date_counts':dict(sorted(collections.Counter(r['input_cutoff_utc'][:10] for r in inventory).items())),
        'runs_recorded_before_2026_11_22':sum(r['recorded_cutoff_before_2026_11_22'] for r in inventory),
        'paired_forecast_feature_reference_runs':sum(r['paired_forecast_feature_references'] for r in inventory),
        'single_history_reference_runs':sum(r['history_reference_count']==1 for r in inventory),
        'all_references_retained_runs':sum(r['all_whitelisted_references_retained'] for r in inventory),
        'unique_whitelisted_source_hashes':len(source_cache),
        'run_inventory':inventory,'new_candidate_games_admitted':0,'new_evaluation_games':0,
        'new_certified_oos_games':0,'passed':True,
        'limitations':['Cutoff metadata is not actual game date or authenticated feature availability',
                       'Recorded LIVE label is not a prospective certification',
                       'References and retained chunk lengths are not independent source-content SHA verification',
                       'Other model-score ledgers and source archives not included in this computed population']}


def validate(database):
    r=audit(database)
    if r!=audit(database): raise AssertionError('Nonrepeatable catalog')
    assert parse_time('2026-11-28T04:30:35Z')==parse_time('2026-11-27T22:30:35-06:00')
    assert allowed('forecasts_r3.csv') and allowed('inputs/nba_history_through_2026-11-27.csv')
    for path in ('inputs/context/accounts.json','betsheet.csv','inputs/nba_history_through_bad.csv','../accounts.sqlite'):
        if allowed(path): raise AssertionError('Nonmodel input accepted')
    negatives=0
    for value in ('2026-11-28T04:30:35','invalid'):
        try: parse_time(value)
        except ValueError: negatives+=1
        else: raise AssertionError('Invalid timestamp accepted')
    r['tests']={'repeatability':True,'aware_timezone_equivalence_checks':1,'allowed_path_checks':2,
                'rejected_nonmodel_paths':4,'invalid_timestamp_rejections':negatives,'database_unchanged':True}
    return r
