"""Read-only official-final and retained ESPN receipt coverage; no scoring."""
import collections
import csv
import hashlib
import io
import json
import math
import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

DB_PIN='0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f'
FEATURE_PIN='c3ea4222a964084c17491b73d53f9fbadd472eac4104103ba4f67204483c3941'
MANIFEST_PIN='70b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95'


def sha(raw): return hashlib.sha256(raw).hexdigest()


def time(value):
    result=datetime.fromisoformat(value.replace('Z','+00:00'))
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError('Naive time')
    return result


def score(value):
    n=float(value)
    if not math.isfinite(n) or n<0 or n!=int(n):
        raise ValueError('Invalid score')
    return int(n)


def classify(matches):
    if not matches: return 'missing'
    if len(matches)!=1: return 'ambiguous'
    r=matches[0]
    if str(r['status']).upper()!='FINAL': return 'nonfinal'
    try:
        a,h=score(r['away_score']),score(r['home_score'])
        if a==h: return 'invalid_scores'
    except (ValueError,TypeError,OverflowError): return 'invalid_scores'
    if not all(r[k] for k in ('espn_game_id','observed_utc','source_file','away_id','home_id')):
        return 'missing_provenance'
    try: time(r['observed_utc'])
    except (ValueError,TypeError): return 'invalid_timestamp'
    return 'official_final_valid'


def verify_body(raw,expected,length):
    if sha(raw)!=expected or len(raw)!=length:
        raise ValueError('Raw ESPN body hash/length mismatch')
    return json.loads(raw)


def audit(database,feature_raw,manifest_raw):
    p=Path(database)
    if sha(p.read_bytes())!=DB_PIN or sha(feature_raw)!=FEATURE_PIN or sha(manifest_raw)!=MANIFEST_PIN:
        raise ValueError('Original source hash mismatch')
    manifest=json.loads(manifest_raw);candidates=manifest['candidates']
    if len(candidates)!=11 or len({c['candidate_sha256'] for c in candidates})!=11:
        raise ValueError('Unexpected fixed cohort')
    rows=list(csv.DictReader(io.StringIO(feature_raw.decode('utf-8-sig'))))
    identities={sha(json.dumps(tuple(r[k] for k in ('Date','Away','Home')),separators=(',',':')).encode()):
                tuple(r[k] for k in ('Date','Away','Home')) for r in rows}
    if len(rows)!=11 or len(identities)!=11 or set(identities)!={c['candidate_sha256'] for c in candidates}:
        raise ValueError('Saved identity mismatch')
    if {k[0] for k in identities.values()}!={'2026-12-14'}:
        raise ValueError('Fixed date mismatch')
    con=sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True);con.row_factory=sqlite3.Row
    con.execute('PRAGMA query_only=ON')
    receipts=[];event_index=collections.defaultdict(list);items=[];observations=[];exceptions=[];used_events=set()
    try:
        for day in sorted({k[0] for k in identities.values()}):
            rr=con.execute('SELECT capture_id,url,requested_date,retrieved_utc,body_sha256,bytes,body,collector '
                           "FROM espn_result_captures WHERE sport='NBA' AND requested_date=?",(day,)).fetchall()
            for r in rr:
                body=verify_body(bytes(r['body']),r['body_sha256'],r['bytes'])
                time(r['retrieved_utc'])
                receipts.append({k:r[k] for k in ('capture_id','url','requested_date','retrieved_utc','body_sha256','bytes','collector')})
                for event in body.get('events',[]):
                    event_index[(day,str(event['id']))].append((r,event))
        for opaque,key in sorted(identities.items()):
            rr=con.execute('SELECT espn_game_id,game_date,away_id,home_id,away_team,home_team,away_score,home_score,'
                           'status,observed_utc,source_file FROM official_game_results '
                           "WHERE sport='NBA' AND game_date=? AND away_team=? AND home_team=?",key).fetchall()
            state=classify(rr);issues=[]
            if state=='missing':
                # Diagnostic metadata only: never use this query to admit an outcome.
                near=con.execute('SELECT espn_game_id,away_team,home_team,away_id,home_id '
                    "FROM official_game_results WHERE sport='NBA' AND game_date=? "
                    'AND (away_team=? OR home_team=?)',key).fetchall()
                if len(near)==1:
                    n=near[0];raw_events=event_index[(key[0],n['espn_game_id'])]
                    raw_identity=False
                    if len(raw_events)==1:
                        _,e=raw_events[0]
                        cc=e.get('competitions',[])
                        if len(cc)==1:
                            tt={v['homeAway']:v for v in cc[0]['competitors']}
                            raw_identity=set(tt)=={'away','home'} and all(
                                str(tt[s]['team']['id'])==str(n[s+'_id']) and
                                tt[s]['team']['displayName']==n[s+'_team'] for s in ('away','home'))
                    exceptions.append({'opaque_game_sha256':opaque,'date':key[0],
                        'prediction_away_label':key[1],'prediction_home_label':key[2],
                        'official_away_label':n['away_team'],'official_home_label':n['home_team'],
                        'proposed_espn_event_id':n['espn_game_id'],
                        'provider_away_id':n['away_id'],'provider_home_id':n['home_id'],
                        'unique_same_date_opponent_candidate':True,
                        'raw_event_provider_identity_verified':raw_identity,
                        'admitted_by_current_exact_name_rule':False})
            if state=='official_final_valid':
                r=rr[0]
                if r['espn_game_id'] in used_events: raise ValueError('Official event reused across candidates')
                used_events.add(r['espn_game_id'])
                matches=event_index[(key[0],r['espn_game_id'])]
                if len(matches)!=1: issues.append('missing_or_ambiguous_raw_event')
                else:
                    capture,event=matches[0]
                    comps=event.get('competitions',[])
                    if len(comps)!=1: issues.append('ambiguous_raw_competition')
                    else:
                        comp=comps[0];status=comp['status']['type']
                        teams={v['homeAway']:v for v in comp['competitors']}
                        if set(teams)!={'home','away'}: issues.append('raw_side_coverage')
                        else:
                            for side in ('away','home'):
                                v=teams[side]
                                if str(v['team']['id'])!=str(r[side+'_id']): issues.append('raw_team_id_mismatch')
                                if v['team']['displayName']!=r[side+'_team']: issues.append('raw_team_name_mismatch')
                                if score(v['score'])!=score(r[side+'_score']): issues.append('raw_score_mismatch')
                        if status.get('completed') is not True or status.get('name')!='STATUS_FINAL':
                            issues.append('raw_not_final')
                        if time(event['date'])!=time(next(c['start_utc'] for c in candidates if c['candidate_sha256']==opaque)): issues.append('candidate_start_mismatch')
                        if str(time(event['date']).astimezone(ZoneInfo('America/Chicago')).date())!=key[0]:
                            issues.append('raw_game_date_mismatch')
                        if time(r['observed_utc'])!=time(capture['retrieved_utc']): issues.append('observed_receipt_time_mismatch')
                        if time(r['observed_utc'])<=time(event['date']): issues.append('observed_before_start')
                        if r['source_file']!='espn:'+capture['capture_id'][:16]: issues.append('official_source_link_mismatch')
                observations.append(r['observed_utc'])
            items.append({'opaque_game_sha256':opaque,'date':key[0],'official_status':state,
                          'espn_game_id':rr[0]['espn_game_id'] if len(rr)==1 else None,
                          'receipt_reconciliation_issues':sorted(set(issues)),
                          'eligible_for_retrospective_outcome_join':state=='official_final_valid' and not issues})
    finally: con.close()
    if sha(p.read_bytes())!=DB_PIN: raise ValueError('Read-only snapshot changed')
    return {'evidence_class':'OFFICIAL_FINAL_AND_ORIGINAL_RECEIPT_COVERAGE_ONLY',
            'database_sha256':DB_PIN,'feature_sha256':FEATURE_PIN,'selection_manifest_sha256':MANIFEST_PIN,
            'candidate_games':11,'official_status_counts':dict(collections.Counter(x['official_status'] for x in items)),
            'eligible_result_joins':sum(x['eligible_for_retrospective_outcome_join'] for x in items),
            'receipt_issue_counts':dict(collections.Counter(k for x in items for k in x['receipt_reconciliation_issues'])),
            'candidate_dates':dict(sorted(collections.Counter(k[0] for k in identities.values()).items())),
            'outcome_observed_min':min(observations) if observations else None,
            'outcome_observed_max':max(observations) if observations else None,
            'verified_original_receipts':receipts,'prediction_source_pins':{'features_r3.csv':FEATURE_PIN},'candidate_manifest':items,
            'unadmitted_identity_exception_diagnostics':exceptions,
            'new_error_return_evaluation_games':0,'new_certified_oos_games':0,
            'passed':all(x['eligible_for_retrospective_outcome_join'] for x in items)}


def validate(database,feature_raw,manifest_raw):
    result=audit(database,feature_raw,manifest_raw)
    if result!=audit(database,feature_raw,manifest_raw): raise AssertionError('Nonrepeatable coverage')
    row={'status':'Final','away_score':100,'home_score':101,'espn_game_id':'1','observed_utc':'2026-11-28T04:00:00+00:00',
         'source_file':'espn:fixture','away_id':'1','home_id':'2'}
    if classify([row])!='official_final_valid': raise AssertionError('Positive final classifier')
    cases=[([], 'missing'),([row,row],'ambiguous'),([dict(row,status='Scheduled')],'nonfinal'),
           ([dict(row,home_score=100)],'invalid_scores'),([dict(row,away_score=-1)],'invalid_scores'),
           ([dict(row,away_score=float('nan'))],'invalid_scores'),
           ([dict(row,away_score=float('inf'))],'invalid_scores'),
           ([dict(row,away_score=1.5)],'invalid_scores'),
           ([dict(row,source_file='')],'missing_provenance'),([dict(row,observed_utc='2026-11-28T04:00:00')],'invalid_timestamp')]
    for rows,expected in cases:
        if classify(rows)!=expected: raise AssertionError('Final reason classification')
    try: verify_body(b'{}','wrong',2)
    except ValueError: pass
    else: raise AssertionError('Altered raw receipt accepted')
    try: verify_body(b'{}',sha(b'{}'),3)
    except ValueError: pass
    else: raise AssertionError('Wrong raw length accepted')
    for z,m in ((feature_raw+b'changed',manifest_raw),(feature_raw,manifest_raw+b' ')):
        try: audit(database,z,m)
        except ValueError: pass
        else: raise AssertionError('Altered original inputs accepted')
    result['tests']={'repeatability':True,'positive_classifier_checks':1,'reason_classifier_checks':len(cases),
                     'altered_raw_receipt_rejected':True,'wrong_raw_length_rejected':True,'altered_input_rejections':2,'database_unchanged':True}
    return result
