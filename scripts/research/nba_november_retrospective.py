"""Fixed-cohort retrospective diagnostics with one preregistered result link.

No fuzzy aliasing, feature changes, fitting, account access or database writes.
"""
import csv
import io
import json
import math
import sqlite3
import statistics
import zipfile
from pathlib import Path
from zoneinfo import ZoneInfo
from scripts.research.nba_november_outcome_coverage import audit as strict_audit, classify, sha, time, score, verify_body

EXCEPTION='771a434e26fcb2d0967e8765bf626cdc3ca3c612b7367c2d709e89f465fd47e6'
EVENT='401910043'
BODY='3843296837ecb602a85d15032647ef609d39d13fbe2aca6d1c4e7a5349f3e7e1'


def check_exception(opaque,key,row,capture,event):
    if opaque!=EXCEPTION or key!=('2026-11-23','Los Angeles Clippers','Houston Rockets'):
        raise ValueError('Exception candidate is outside contract')
    expected={'espn_game_id':EVENT,'game_date':'2026-11-23','away_team':'LA Clippers',
              'home_team':'Houston Rockets','away_id':'12','home_id':'10'}
    if any(str(row[k])!=v for k,v in expected.items()) or classify([row])!='official_final_valid':
        raise ValueError('Exception official identity/finality mismatch')
    if capture['body_sha256']!=BODY or capture['requested_date']!=key[0] or str(event['id'])!=EVENT:
        raise ValueError('Exception receipt/event mismatch')
    if len(event.get('competitions',[]))!=1:
        raise ValueError('Exception competition ambiguity')
    comp=event['competitions'][0];teams={v['homeAway']:v for v in comp['competitors']}
    if set(teams)!={'home','away'} or len(comp['competitors'])!=2:
        raise ValueError('Exception side ambiguity')
    for side in ('away','home'):
        v=teams[side]
        if str(v['team']['id'])!=str(row[side+'_id']) or v['team']['displayName']!=row[side+'_team'] or score(v['score'])!=score(row[side+'_score']):
            raise ValueError('Exception raw team/score mismatch')
    status=comp['status']['type']
    if status.get('completed') is not True or status.get('name')!='STATUS_FINAL':
        raise ValueError('Exception raw result not final')
    if str(time(event['date']).astimezone(ZoneInfo('America/Chicago')).date())!=key[0]:
        raise ValueError('Exception raw game date mismatch')
    if time(row['observed_utc'])!=time(capture['retrieved_utc']) or time(row['observed_utc'])<=time(event['date']):
        raise ValueError('Exception observation time mismatch')
    if row['source_file']!='espn:'+capture['capture_id'][:16]:
        raise ValueError('Exception source link mismatch')


def losses(pred,away,home):
    m,t,p=pred
    if not all(math.isfinite(x) for x in pred) or not 0<p<1:
        raise ValueError('Invalid structural forecast')
    em=m-(home-away);et=t-(home+away);y=int(home>away)
    return {'margin_mae':abs(em),'margin_mse':em*em,'margin_bias':em,
            'total_mae':abs(et),'total_mse':et*et,'total_bias':et,
            'ml_brier':(p-y)**2,'ml_logloss':-math.log(p if y else 1-p)}


def summarize(frames):
    result={'n':len(frames),'models':{},'neutral_controls':{},'r3_margin_error_wins_ties_losses':[0,0,0]}
    for model in ('r3','r4'):
        values=[f[model] for f in frames]
        d={k:statistics.mean(v[k] for v in values) for k in values[0]}
        d['margin_rmse']=math.sqrt(d.pop('margin_mse'));d['total_rmse']=math.sqrt(d.pop('total_mse'))
        result['models'][model]=d
    result['r3_minus_r4']={k:result['models']['r3'][k]-result['models']['r4'][k] for k in result['models']['r3']}
    for f in frames:
        a,b=f['r3']['margin_mae'],f['r4']['margin_mae']
        result['r3_margin_error_wins_ties_losses'][0 if a<b else 1 if a==b else 2]+=1
    result['neutral_controls']={'margin_mae':statistics.mean(abs(f['actual_margin']) for f in frames),
        'margin_rmse':math.sqrt(statistics.mean(f['actual_margin']**2 for f in frames)),
        'ml_brier':.25,'ml_logloss':math.log(2),'home_wins':sum(f['actual_margin']>0 for f in frames)}
    return result


def evaluate(database,archive_raw,manifest_raw):
    strict=strict_audit(database,archive_raw,manifest_raw)
    missing=[x['opaque_game_sha256'] for x in strict['candidate_manifest'] if not x['eligible_for_retrospective_outcome_join']]
    if strict['eligible_result_joins']!=16 or missing!=[EXCEPTION]:
        raise ValueError('Unexpected change to strict outcome gate')
    manifest=json.loads(manifest_raw);con=sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro',uri=True)
    con.row_factory=sqlite3.Row;con.execute('PRAGMA query_only=ON')
    frames=[];cache={};source_pins={};exception_fixture=None
    try:
        with zipfile.ZipFile(io.BytesIO(archive_raw)) as z:
            def read(path):
                if path not in cache:
                    raw=z.read(path)
                    if sha(raw)!=manifest['source_pins'][path]: raise ValueError('Saved forecast source hash mismatch')
                    source_pins[path]=sha(raw)
                    cache[path]=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
                return cache[path]
            for candidate in manifest['selected_game_manifest']:
                opaque=candidate['opaque_game_sha256'];folder='platform/live_platform/runs/'+candidate['batch_id']+'/'
                keys={(r['date'],r['away'],r['home']) for r in read(folder+'PREDICTIONS.csv') if sha(r['game_key'].encode())==opaque}
                if len(keys)!=1: raise ValueError('Ambiguous saved game key')
                key=next(iter(keys))
                columns='espn_game_id,game_date,away_id,home_id,away_team,home_team,away_score,home_score,status,observed_utc,source_file'
                if opaque==EXCEPTION:
                    rr=con.execute('SELECT '+columns+" FROM official_game_results WHERE sport='NBA' AND espn_game_id=? AND game_date=?",(EVENT,key[0])).fetchall()
                    if len(rr)!=1: raise ValueError('Exception result not unique')
                    caps=con.execute("SELECT capture_id,requested_date,retrieved_utc,body_sha256,bytes,body FROM espn_result_captures WHERE sport='NBA' AND requested_date=? AND body_sha256=?",(key[0],BODY)).fetchall()
                    if len(caps)!=1: raise ValueError('Exception receipt not unique')
                    cap=caps[0];body=verify_body(bytes(cap['body']),BODY,cap['bytes']);events=[e for e in body['events'] if str(e['id'])==EVENT]
                    if len(events)!=1: raise ValueError('Exception raw event not unique')
                    check_exception(opaque,key,rr[0],cap,events[0])
                    exception_fixture=(opaque,key,dict(rr[0]),dict(cap),events[0])
                else:
                    rr=con.execute('SELECT '+columns+" FROM official_game_results WHERE sport='NBA' AND game_date=? AND away_team=? AND home_team=?",key).fetchall()
                if classify(rr)!='official_final_valid': raise ValueError('Outcome gate not complete')
                r=rr[0];a,h=score(r['away_score']),score(r['home_score']);frame={'date':key[0],'actual_margin':h-a}
                for model in ('r3','r4'):
                    path=folder+'frozen_'+model+'/NBA_V27_OCT29_FEATURES.csv'
                    if manifest['source_pins'][path]!=candidate['frozen_feature_pins'][model]: raise ValueError('Model-specific selected feature pin mismatch')
                    rows=[v for v in read(path) if (v['Date'],v['Away'],v['Home'])==key]
                    if len(rows)!=1: raise ValueError('Saved model output missing/ambiguous')
                    pred=tuple(float(rows[0][f]) for f in ('Predicted_Home_Margin','Predicted_Total','Structural_Home_WinP'))
                    frame[model]=losses(pred,a,h)
                frames.append(frame)
    finally: con.close()
    if len(frames)!=17 or sha(Path(database).read_bytes())!=strict['database_sha256']:
        raise ValueError('Evaluation coverage/snapshot changed')
    result={'evidence_class':'FIXED_NOVEMBER_RETAINED_RETROSPECTIVE_UNCERTIFIED_OOS',
        'candidate_games':17,'included_games':17,'excluded_games':0,'strict_exact_name_joins':16,
        'preregistered_result_only_identity_joins':1,'new_certified_oos_games':0,
        'archive_sha256':strict['archive_sha256'],'database_sha256':strict['database_sha256'],
        'selection_manifest_sha256':strict['selection_manifest_sha256'],'source_pins':source_pins,
        'verified_original_receipts':strict['verified_original_receipts'],'overall':summarize(frames),
        'by_date':{day:summarize([f for f in frames if f['date']==day]) for day in sorted({f['date'] for f in frames})},
        'identity_mapping':{'candidate_sha256':EXCEPTION,'date':'2026-11-23','forecast_away_label':'Los Angeles Clippers',
            'provider_away_label':'LA Clippers','home_label':'Houston Rockets','event_id':EVENT,
            'provider_away_id':'12','provider_home_id':'10','retained_receipt_sha256':BODY,'feature_history_changed':False},
        'passed':True,'no_calibration_fit':True,'returns_kelly_actual_cash':'UNAVAILABLE'}
    return result,exception_fixture


def validate(database,archive_raw,manifest_raw):
    result,fixture=evaluate(database,archive_raw,manifest_raw)
    if result!=evaluate(database,archive_raw,manifest_raw)[0]: raise AssertionError('Nonrepeatable metrics')
    opaque,key,row,cap,event=fixture;badcases=[]
    badcases.append(('wrong_candidate',('wrong',key,row,cap,event)))
    badcases.append(('wrong_date',(opaque,('2026-11-22',key[1],key[2]),row,cap,event)))
    for name,patch in [('wrong_event',{'espn_game_id':'wrong'}),('wrong_team',{'away_id':'wrong'}),
                       ('wrong_score',{'away_score':row['away_score']+1}),('nonfinal',{'status':'Scheduled'})]:
        badcases.append((name,(opaque,key,dict(row,**patch),cap,event)))
    badcases.append(('wrong_receipt',(opaque,key,row,dict(cap,body_sha256='wrong'),event)))
    for name,args in badcases:
        try: check_exception(*args)
        except ValueError: pass
        else: raise AssertionError('Identity negative accepted: '+name)
    test=losses((1.,201.,.75),100,101)
    if test['margin_mae']!=0 or test['total_mae']!=0 or test['ml_brier']!=.0625 or abs(test['ml_logloss']+math.log(.75))>1e-15:
        raise AssertionError('Analytical loss test failed')
    for p in (0.,1.,float('nan')):
        try: losses((0.,200.,p),100,101)
        except ValueError: pass
        else: raise AssertionError('Invalid probability accepted')
    result['tests']={'repeatability':True,'identity_contract_negative_rejections':len(badcases),
                     'analytical_loss_checks':4,'invalid_probability_rejections':3,'database_unchanged':True}
    return result
