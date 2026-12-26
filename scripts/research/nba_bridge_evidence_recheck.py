"""Read-only bridge identity/content and retained receipt coverage audit."""
import collections
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import sqlite3
from datetime import datetime

BRIDGE='4a72884d528e0d13796c7da543abfb1a60157823511e58551bb12807d5ba96c9'
DATABASE='0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f'


def sha(raw): return hashlib.sha256(raw).hexdigest()


def valid_final(row):
    if str(row['status']).upper()!='FINAL': return False
    try:
        a,h=float(row['away_score']),float(row['home_score'])
        t=datetime.fromisoformat(row['observed_utc'].replace('Z','+00:00'))
        return (all(math.isfinite(v) and v>=0 and v==int(v) for v in (a,h)) and a!=h
                and bool(row['espn_game_id']) and bool(row['away_id']) and bool(row['home_id'])
                and bool(row['source_file']) and t.tzinfo is not None and t.utcoffset() is not None)
    except (ValueError,TypeError,OverflowError): return False


def audit(database,bridge_raw):
    p=Path(database)
    if sha(bridge_raw)!=BRIDGE or sha(p.read_bytes())!=DATABASE:
        raise ValueError('Source fingerprint mismatch')
    bridge=list(csv.DictReader(io.StringIO(bridge_raw.decode('utf-8-sig'))))
    if len(bridge)!=47 or len({r['game_key'] for r in bridge})!=47:
        raise ValueError('Bridge population mismatch')
    con=sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True);con.row_factory=sqlite3.Row
    con.execute('PRAGMA query_only=ON')
    items=[];source_counts=collections.Counter();observed=[];near=[];raw_counts={};issues=collections.Counter()
    official_by_day={}
    try:
        for day in sorted({r['date'] for r in bridge}):
            official_by_day[day]=con.execute("SELECT count(*) FROM official_game_results WHERE sport='NBA' AND game_date=?",(day,)).fetchone()[0]
            espn=con.execute("SELECT count(*) FROM espn_result_captures WHERE sport='NBA' AND requested_date=?",(day,)).fetchone()[0]
            other=con.execute("SELECT count(*) FROM official_result_captures WHERE sport='NBA' AND date_ct=?",(day,)).fetchone()[0]
            raw_counts[day]={'espn_captures':espn,'other_official_captures':other}
            if espn or other:
                raise ValueError('Receipt inventory changed; requires separate raw reconciliation')
        for r in bridge:
            opaque=sha(r['game_key'].encode());key=(r['date'],r['away'],r['home'])
            rows=con.execute("SELECT espn_game_id,away_id,home_id,away_team,home_team,away_score,home_score,status,observed_utc,source_file "
                             "FROM official_game_results WHERE sport='NBA' AND game_date=? AND away_team=? AND home_team=?",key).fetchall()
            state='missing' if not rows else 'ambiguous' if len(rows)!=1 else 'matched'
            equal=False;valid=False;lineage=None
            if state=='matched':
                m=rows[0];valid=valid_final(m)
                equal=(float(r['away_score']),float(r['home_score']))==(float(m['away_score']),float(m['home_score']))
                lineage=m['source_file'];source_counts[lineage]+=1;observed.append(m['observed_utc'])
                if not m['away_id'] or not m['home_id']: issues['missing_provider_team_ids']+=1
                if str(m['status']).upper()!='FINAL': issues['not_final_status']+=1
                if not m['espn_game_id']: issues['missing_provider_event_id']+=1
                if not m['source_file']: issues['missing_source_file']+=1
            if state=='missing':
                candidates=con.execute("SELECT espn_game_id,away_id,home_id,away_team,home_team,source_file "
                    "FROM official_game_results WHERE sport='NBA' AND game_date=? AND (away_team=? OR home_team=?)",key).fetchall()
                if len(candidates)==1:
                    n=candidates[0]
                    near.append({'bridge_game_sha256':opaque,'date':r['date'],
                                 'bridge_away_label':r['away'],'bridge_home_label':r['home'],
                                 'recorded_away_label':n['away_team'],'recorded_home_label':n['home_team'],
                                 'espn_game_id':n['espn_game_id'],'provider_away_id':n['away_id'],
                                 'provider_home_id':n['home_id'],'source_file':n['source_file'],
                                 'admitted':False,'reason':'NO_ORIGINAL_PROVIDER_RECEIPT_OR_PREREGISTERED_IDENTITY_EXCEPTION'})
            items.append({'bridge_game_sha256':opaque,'date':r['date'],'key_status':state,
                          'score_equal':equal,'valid_normalized_final':valid,'normalized_source_file':lineage,
                          'independent_provider_receipt_verified':False})
    finally: con.close()
    if sha(p.read_bytes())!=DATABASE: raise ValueError('Database changed')
    return {'evidence_class':'BRIDGE_NORMALIZED_METADATA_AND_RAW_RECEIPT_COVERAGE',
            'bridge_sha256':BRIDGE,'database_sha256':DATABASE,'bridge_games':47,
            'bridge_date_counts':dict(sorted(collections.Counter(r['date'] for r in bridge).items())),
            'bridge_source_label_counts':dict(collections.Counter(r['source'] for r in bridge)),
            'official_result_rows_by_date':official_by_day,'key_status_counts':dict(collections.Counter(i['key_status'] for i in items)),
            'matched_equal_scores':sum(i['key_status']=='matched' and i['score_equal'] for i in items),
            'matched_valid_normalized_finals':sum(i['key_status']=='matched' and i['valid_normalized_final'] for i in items),
            'matched_normalized_provenance_issue_counts':dict(issues),
            'matched_score_conflicts':sum(i['key_status']=='matched' and not i['score_equal'] for i in items),
            'normalized_source_counts':dict(source_counts),'raw_capture_counts_by_date':raw_counts,
            'observed_min':min(observed) if observed else None,'observed_max':max(observed) if observed else None,
            'provider_receipt_verified_games':0,'newly_corroborated_bridge_games':0,
            'unadmitted_name_variant_diagnostics':near,'candidate_manifest':items,
            'new_evaluation_games':0,'new_certified_oos_games':0,'passed':True}


def validate(database,bridge_raw):
    r=audit(database,bridge_raw)
    if r!=audit(database,bridge_raw): raise AssertionError('Nonrepeatable audit')
    rejects=0
    try: audit(database,bridge_raw+b' ')
    except ValueError: rejects+=1
    else: raise AssertionError('Changed bridge accepted')
    row={'status':'Final','away_score':100,'home_score':101,'observed_utc':'2026-11-10T13:27:10+00:00',
         'espn_game_id':'1','away_id':'2','home_id':'3','source_file':'fixture.json'}
    assert valid_final(row)
    bad=[{'status':'Scheduled'},{'home_score':100},{'away_score':-1},{'away_score':1.5},
         {'away_score':float('nan')},{'away_score':float('inf')},{'source_file':''},
         {'observed_utc':'2026-11-10T13:27:10'},{'espn_game_id':''}]
    for patch in bad:
        if valid_final(dict(row,**patch)): raise AssertionError('Invalid normalized final accepted')
    r['tests']={'repeatability':True,'changed_source_rejections':rejects,'positive_classifier_checks':1,
                'negative_classifier_checks':len(bad),'database_unchanged':True}
    return r
