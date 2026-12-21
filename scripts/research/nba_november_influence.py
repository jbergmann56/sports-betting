"""Fixed November paired influence diagnostics; no selection or model changes."""
import csv
import io
import json
import math
import sqlite3
import statistics
import zipfile
from pathlib import Path
from scripts.research.nba_november_retrospective import evaluate, losses, summarize, EXCEPTION, EVENT, sha

BASELINE='25d25d55ad12f2cac531e4828e908c1020bc2288ff9040890330e5191d40202b'
METRICS=('margin_mae','margin_rmse','ml_brier','ml_logloss')
LOSSES=('margin_mae','margin_mse','ml_brier','ml_logloss')


def signs(values):
    return {'r3_lower':sum(v < -1e-12 for v in values),
            'tied_within_1e_12':sum(abs(v)<=1e-12 for v in values),
            'r4_lower':sum(v > 1e-12 for v in values),
            'minimum_r3_minus_r4':min(values),'maximum_r3_minus_r4':max(values)}


def diagnose(frames):
    if len(frames)<2 or len({f['opaque'] for f in frames})!=len(frames):
        raise ValueError('Insufficient/duplicate paired game keys')
    if any(len(f['opaque'])!=64 for f in frames):
        raise ValueError('Invalid opaque game key')
    if any(not math.isfinite(f[m][k]) for f in frames for m in ('r3','r4') for k in LOSSES):
        raise ValueError('Nonfinite paired loss')
    full=summarize(frames);contributions={};max_residual=0.
    for metric in LOSSES:
        deltas=[(f['opaque'],f['date'],f['r3'][metric]-f['r4'][metric]) for f in frames]
        total=math.fsum(v for _,_,v in deltas)
        expected=(statistics.mean(f['r3'][metric] for f in frames)-statistics.mean(f['r4'][metric] for f in frames))
        residual=abs(total/len(frames)-expected);max_residual=max(max_residual,residual)
        if residual>1e-10: raise AssertionError('Paired loss additive identity failed')
        positive=[v for _,_,v in deltas if v>0];negative=[v for _,_,v in deltas if v<0]
        largest=max(deltas,key=lambda v:(v[2],v[0]));absolute=max(deltas,key=lambda v:(abs(v[2]),v[0]))
        contributions[metric]={
            'r3_lower_games':sum(v < -1e-12 for _,_,v in deltas),
            'ties_within_1e_12':sum(abs(v)<=1e-12 for _,_,v in deltas),
            'r4_lower_games':sum(v > 1e-12 for _,_,v in deltas),
            'sum_r3_minus_r4':total,'mean_r3_minus_r4':total/len(frames),
            'sum_positive_delta':math.fsum(positive),'sum_negative_delta':math.fsum(negative),
            'largest_positive_delta':largest[2] if largest[2]>0 else None,
            'largest_positive_fraction_of_positive_sum':largest[2]/math.fsum(positive) if positive else None,
            'largest_absolute_delta':absolute[2],
            'largest_absolute_opaque_game':absolute[0],'largest_absolute_date':absolute[1]}
    loo=[summarize([g for g in frames if g['opaque']!=f['opaque']]) for f in frames]
    dates=sorted({f['date'] for f in frames})
    if len(dates)<2: raise ValueError('At least two dates required')
    delete_date={d:summarize([f for f in frames if f['date']!=d]) for d in dates}
    return {'n':len(frames),'full':full,'paired_loss_contributions':contributions,
            'maximum_additive_mean_residual':max_residual,
            'leave_one_game_out':{'comparisons':len(loo),'remaining_n':len(frames)-1,
                'metrics':{m:signs([r['r3_minus_r4'][m] for r in loo]) for m in METRICS}},
            'leave_one_date_out':{'comparisons':len(delete_date),'results':{
                d:{'remaining_n':r['n'],'r3_minus_r4':{m:r['r3_minus_r4'][m] for m in METRICS}}
                for d,r in delete_date.items()}}}


def audit(database,archive_raw,manifest_raw,baseline_raw):
    if sha(baseline_raw)!=BASELINE: raise ValueError('04:00 baseline hash mismatch')
    baseline,_=evaluate(database,archive_raw,manifest_raw)
    expected=json.loads(baseline_raw)
    if baseline['overall']!=expected['overall']: raise ValueError('Baseline replay mismatch')
    manifest=json.loads(manifest_raw);frames=[];cache={}
    con=sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro',uri=True)
    con.execute('PRAGMA query_only=ON')
    try:
        with zipfile.ZipFile(io.BytesIO(archive_raw)) as z:
            def read(path):
                if path not in cache:
                    raw=z.read(path)
                    if sha(raw)!=manifest['source_pins'][path]: raise ValueError('Forecast source pin mismatch')
                    cache[path]=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
                return cache[path]
            for c in manifest['selected_game_manifest']:
                folder='platform/live_platform/runs/'+c['batch_id']+'/'
                keys={(r['date'],r['away'],r['home']) for r in read(folder+'PREDICTIONS.csv')
                      if sha(r['game_key'].encode())==c['opaque_game_sha256']}
                if len(keys)!=1: raise ValueError('Ambiguous candidate identity')
                key=next(iter(keys))
                if c['opaque_game_sha256']==EXCEPTION:
                    rr=con.execute("SELECT away_score,home_score FROM official_game_results WHERE sport='NBA' AND game_date=? AND espn_game_id=?",(key[0],EVENT)).fetchall()
                else:
                    rr=con.execute("SELECT away_score,home_score FROM official_game_results WHERE sport='NBA' AND game_date=? AND away_team=? AND home_team=?",key).fetchall()
                if len(rr)!=1: raise ValueError('Previously verified result no longer unique')
                away,home=rr[0];frame={'opaque':c['opaque_game_sha256'],'date':key[0],'actual_margin':home-away}
                for model in ('r3','r4'):
                    path=folder+'frozen_'+model+'/NBA_V27_OCT29_FEATURES.csv'
                    rows=[r for r in read(path) if (r['Date'],r['Away'],r['Home'])==key]
                    if len(rows)!=1: raise ValueError('Missing/ambiguous structural forecast')
                    pred=tuple(float(rows[0][k]) for k in ('Predicted_Home_Margin','Predicted_Total','Structural_Home_WinP'))
                    frame[model]=losses(pred,away,home)
                frames.append(frame)
    finally: con.close()
    result=diagnose(frames)
    if result['full']!=baseline['overall'] or sha(Path(database).read_bytes())!=baseline['database_sha256']:
        raise ValueError('Influence baseline/snapshot drift')
    return {'evidence_class':'FIXED_NOVEMBER_RETROSPECTIVE_PAIRED_INFLUENCE',
            'archive_sha256':baseline['archive_sha256'],'database_sha256':baseline['database_sha256'],
            'selection_manifest_sha256':baseline['selection_manifest_sha256'],'baseline_0400_sha256':BASELINE,
            'candidate_games':17,'new_evaluation_games':0,'new_certified_oos_games':0,
            'diagnostics':result,'formal_confidence_intervals':'NOT_ESTIMATED_TWO_DATES',
            'returns_kelly_actual_cash':'UNAVAILABLE','passed':True}


def validate(database,archive_raw,manifest_raw,baseline_raw):
    result=audit(database,archive_raw,manifest_raw,baseline_raw)
    if result!=audit(database,archive_raw,manifest_raw,baseline_raw): raise AssertionError('Influence repeatability failed')
    fixture=[]
    for i,(m3,m4) in enumerate(((0.,2.),(4.,3.))):
        fixture.append({'opaque':sha(str(i).encode()),'date':'2026-11-2'+str(i+2),'actual_margin':1,
                        'r3':losses((m3,201.,.6),100,101),'r4':losses((m4,201.,.5),100,101)})
    t=diagnose(fixture)
    if t['paired_loss_contributions']['margin_mse']['sum_r3_minus_r4']!=5 or t['full']['r3_minus_r4']['margin_mae']!=.5:
        raise AssertionError('Analytical influence sums failed')
    if t['leave_one_game_out']['metrics']['margin_rmse']['tied_within_1e_12']!=1:
        raise AssertionError('Analytical deletion test failed')
    for bad in ([fixture[0],fixture[0]],[dict(fixture[0],opaque='bad'),fixture[1]]):
        try: diagnose(bad)
        except ValueError: pass
        else: raise AssertionError('Invalid game key accepted')
    try: audit(database,archive_raw,manifest_raw,baseline_raw+b' ')
    except ValueError: pass
    else: raise AssertionError('Altered baseline accepted')
    result['tests']={'repeatability':True,'baseline_exact_reproduction':True,'additive_loss_checks':4,
                     'analytical_influence_checks':3,'invalid_key_rejections':2,'altered_baseline_rejected':True,
                     'database_unchanged':True}
    return result
