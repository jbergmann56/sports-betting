"""Read-only source discovery from older NBA model-score metadata."""
import collections
from datetime import datetime,timezone
import hashlib
from pathlib import Path
import sqlite3

DATABASE='0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f'
R3='NBA_AUTHORITATIVE_R3_20261029'
R4='NBA_PREVIOUS_PRODUCTION_R4_20261030'


def sha(raw): return hashlib.sha256(raw).hexdigest()


def timestamp(value):
    if value is None or value=='': return None
    t=datetime.fromisoformat(value.replace('Z','+00:00'))
    if t.tzinfo is None or t.utcoffset() is None: raise ValueError('Naive recorded time')
    return t.astimezone(timezone.utc)


def exact_pairs(rows):
    grouped=collections.defaultdict(collections.Counter)
    for r in rows:
        if r['model_version'] in (R3,R4) and all(r[k] for k in ('batch_id','game_key','market')):
            grouped[(r['batch_id'],r['game_key'],r['market'])][r['model_version']]+=1
    paired=[k for k,v in grouped.items() if v[R3]==v[R4]==1]
    ambiguous=sum(v[R3]>1 or v[R4]>1 for v in grouped.values())
    return {'exact_label_contract_pairs':len(paired),
            'paired_batch_game_keys':len({k[:2] for k in paired}),
            'paired_unique_game_keys':len({k[1] for k in paired}),
            'ambiguous_exact_label_contract_keys':ambiguous,
            'unpaired_exact_label_contract_keys':len(grouped)-len(paired)-ambiguous}


def audit(database):
    p=Path(database)
    if sha(p.read_bytes())!=DATABASE: raise ValueError('Model snapshot mismatch')
    con=sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True);con.row_factory=sqlite3.Row
    con.execute('PRAGMA query_only=ON')
    source_inventory=[]
    try:
        rows=[dict(r) for r in con.execute("SELECT score_id,batch_id,event_id,game_key,market,model_version,"
            "quote_captured_utc,scored_at_utc,scored_time_provenance,model_probability_asof_utc,release_id,"
            "source_file,source_sha256 FROM model_scores WHERE sport='NBA' ORDER BY batch_id,score_id")]
        if not rows or len({r['score_id'] for r in rows})!=len(rows): raise ValueError('Missing/duplicate score identities')
        sources=sorted({(r['batch_id'],r['source_file'],r['source_sha256']) for r in rows})
        for batch,name,pin in sources:
            sf=con.execute('SELECT source_name,file_sha256,source_library_id FROM source_files WHERE batch_id=? AND file_sha256=?',(batch,pin)).fetchall()
            md=con.execute('SELECT bytes,chunk_count FROM md_source_files WHERE sha256=?',(pin,)).fetchall()
            chunks=con.execute('SELECT count(*),sum(length(data)) FROM md_source_file_chunks WHERE sha256=?',(pin,)).fetchone()
            source_inventory.append({'batch_id':batch,'source_file':name,'source_sha256':pin,
                'source_files_hash_matches':len(sf),'source_file_names':[r['source_name'] for r in sf],
                'library_reference_present':any(bool(r['source_library_id']) for r in sf),
                'source_library_ids':sorted({r['source_library_id'] for r in sf if r['source_library_id']}),
                'modeldata_registered_source_rows':len(md),'modeldata_stored_chunks':chunks[0],
                'modeldata_stored_bytes':chunks[1]})
    finally: con.close()
    times={};invalid={};missing={}
    for field in ('quote_captured_utc','scored_at_utc','model_probability_asof_utc'):
        tt=[];bad=0;absent=0
        for r in rows:
            try: t=timestamp(r[field])
            except (ValueError,TypeError): bad+=1;continue
            if t is None: absent+=1
            else: tt.append(t)
        times[field]={'first':min(tt).isoformat() if tt else None,'last':max(tt).isoformat() if tt else None,
                      'valid_rows':len(tt),'missing_rows':absent,'invalid_rows':bad}
    batches=[]
    for batch in sorted({r['batch_id'] for r in rows}):
        rr=[r for r in rows if r['batch_id']==batch]
        batches.append({'batch_id':batch,'rows':len(rr),'unique_game_keys':len({r['game_key'] for r in rr}),
            'recorded_quote_first':min(r['quote_captured_utc'] for r in rr if r['quote_captured_utc']),
            'recorded_quote_last':max(r['quote_captured_utc'] for r in rr if r['quote_captured_utc']),
            'model_label_counts':dict(collections.Counter(r['model_version'] for r in rr)),
            'score_time_provenance_counts':dict(collections.Counter(r['scored_time_provenance'] for r in rr)),
            'source_fingerprints':sorted({r['source_sha256'] for r in rr}),**exact_pairs(rr)})
    if sha(p.read_bytes())!=DATABASE: raise ValueError('Private snapshot changed')
    return {'evidence_class':'OLDER_NBA_OBSERVED_SCORE_METADATA_DISCOVERY','database_sha256':DATABASE,
        'nba_score_rows':len(rows),'batches':len(batches),'unique_game_keys':len({r['game_key'] for r in rows}),
        'unique_nonempty_event_ids':len({r['event_id'] for r in rows if r['event_id']}),
        'missing_event_id_rows':sum(not r['event_id'] for r in rows),
        'missing_release_id_rows':sum(not r['release_id'] for r in rows),
        'model_label_counts':dict(collections.Counter(r['model_version'] for r in rows)),
        'market_counts':dict(collections.Counter(r['market'] for r in rows)),
        'score_time_provenance_counts':dict(collections.Counter(r['scored_time_provenance'] for r in rows)),
        'recorded_times':times,'exact_label_pairing':exact_pairs(rows),
        'source_groups':len(source_inventory),'unique_source_hashes':len({r['source_sha256'] for r in rows}),
        'source_inventory':source_inventory,'batch_inventory':batches,
        'new_candidate_games_admitted':0,'new_evaluation_games':0,'new_certified_oos_games':0,
        'actual_game_dates_verified':False,'frozen_release_identity_verified':False,
        'source_contents_recovered':False,'feature_counts_computed':False,'passed':True}


def validate(database):
    r=audit(database)
    if r!=audit(database): raise AssertionError('Nonrepeatable metadata audit')
    assert timestamp(None) is None and timestamp('') is None
    assert timestamp('2026-11-06T22:00:00Z')==timestamp('2026-11-06T16:00:00-06:00')
    fixture=[{'batch_id':'b','game_key':'g','market':'Spread','model_version':m} for m in (R3,R4)]
    assert exact_pairs(fixture)['exact_label_contract_pairs']==1
    assert exact_pairs(fixture+[fixture[0]])['ambiguous_exact_label_contract_keys']==1
    assert exact_pairs([dict(fixture[0],model_version='unverified'),fixture[1]])['exact_label_contract_pairs']==0
    assert exact_pairs([fixture[0],dict(fixture[1],batch_id='other')])['exact_label_contract_pairs']==0
    assert exact_pairs([fixture[0],dict(fixture[1],game_key=None)])['exact_label_contract_pairs']==0
    bad=0
    for value in ('invalid','2026-11-06T22:00:00'):
        try: timestamp(value)
        except ValueError: bad+=1
        else: raise AssertionError('Invalid time accepted')
    r['tests']={'repeatability':True,'missing_time_checks':2,'timezone_equivalence_checks':1,
                'pairing_fixture_checks':5,'invalid_time_rejections':bad,'database_unchanged':True}
    return r
