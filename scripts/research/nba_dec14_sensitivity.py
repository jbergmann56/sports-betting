"""Fixed December14 paired game deletion and influence diagnostics, research only."""
import json
import math
import sqlite3
import statistics
from pathlib import Path
from scripts.research.nba_dec14_retrospective import evaluate, predictions
from scripts.research.nba_dec14_outcome_coverage import sha, score
from scripts.research.nba_november_retrospective import losses, summarize

BASELINE='7402082c20892438c4108f9b527e44929dd62bb2a1205f496fe013554a82c372'
EVALUATOR='f7df8651aeb80978f86784d060baca1a6dbc6295c9f3a1054583d6d867d19d02'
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
    return {'n':len(frames),'full':full,'paired_loss_contributions':contributions,
            'maximum_additive_mean_residual':max_residual,
            'leave_one_game_out':{'comparisons':len(loo),'remaining_n':len(frames)-1,
                'metrics':{m:signs([r['r3_minus_r4'][m] for r in loo]) for m in METRICS}},
            'leave_one_date_out': 'UNAVAILABLE_SINGLE_DATE',
            'omitted_game_results': [{ 'omitted_candidate_sha256':f['opaque'],
                 'r3_minus_r4': {m:r['r3_minus_r4'][m] for m in METRICS}}
                 for f,r in zip(frames,loo)]}


def audit(database, files, source_raw, coverage_raw, baseline_raw):
    if sha(baseline_raw) != BASELINE:
        raise ValueError('Baseline hash mismatch')
    if sha(Path(__file__).with_name('nba_dec14_retrospective.py').read_bytes()) != EVALUATOR:
        raise ValueError('Evaluator hash mismatch')
    baseline = evaluate(database,files,source_raw,coverage_raw)
    expected = json.loads(baseline_raw)
    if baseline != {k:v for k,v in expected.items() if k != 'tests'}:
        raise ValueError('Full baseline replay mismatch')
    admitted = json.loads(coverage_raw)
    ids = {c['candidate_sha256'] for c in json.loads(source_raw)['candidates']}
    preds = {m:predictions(files[n],ids) for m,n in
             (('r3','forecasts_r3.csv'),('r4','forecasts.csv'))}
    frames = []
    con = sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro',uri=True)
    con.execute('PRAGMA query_only=ON')
    try:
        for c in admitted['candidate_manifest']:
            cid = c['opaque_game_sha256']
            rows = con.execute("SELECT away_score,home_score FROM official_game_results "
                               "WHERE sport='NBA' AND game_date=? AND espn_game_id=?",
                               (c['date'],c['espn_game_id'])).fetchall()
            if len(rows)!=1:
                raise ValueError('Final identity no longer unique')
            a,h = map(score,rows[0])
            frames.append({'opaque':cid,'date':c['date'],'actual_margin':h-a,
                           **{m:losses(preds[m][cid],a,h) for m in ('r3','r4')}})
    finally:
        con.close()
    diagnostics = diagnose(frames)
    if len(frames)!=11 or diagnostics['full'] != baseline['overall']:
        raise ValueError('Sensitivity population/full result drift')
    if sha(Path(database).read_bytes()) != baseline['database_sha256']:
        raise ValueError('Database changed')
    totals_equal = all(f['r3'][k]==f['r4'][k] for f in frames
                       for k in ('total_mae','total_mse','total_bias'))
    return {'evidence_class':'DEC14_FIXED_RETROSPECTIVE_GAME_DELETION_SENSITIVITY',
            'baseline_sha256':BASELINE,'evaluator_sha256':EVALUATOR,
            'database_sha256':baseline['database_sha256'],
            'source_manifest_sha256':baseline['source_manifest_sha256'],
            'coverage_manifest_sha256':baseline['coverage_manifest_sha256'],
            'candidate_games':11,'new_evaluation_games':0,'new_certified_oos_games':0,
            'diagnostics':diagnostics,'totals_equal_for_all_games':totals_equal,
            'confidence_intervals':'NOT_ESTIMATED','returns_kelly_actual_cash':'UNAVAILABLE',
            'passed':True}


def validate(database, files, source_raw, coverage_raw, baseline_raw):
    result = audit(database,files,source_raw,coverage_raw,baseline_raw)
    if result != audit(database,files,source_raw,coverage_raw,baseline_raw):
        raise AssertionError('Nonrepeatable sensitivity result')
    fixture = [{'opaque':sha(str(i).encode()),'date':'2026-12-14','actual_margin':1,
                'r3':losses((m3,201.,.6),100,101),'r4':losses((m4,201.,.5),100,101)}
               for i,(m3,m4) in enumerate(((0.,2.),(4.,3.)))]
    r = diagnose(fixture)
    assert r['paired_loss_contributions']['margin_mse']['sum_r3_minus_r4']==5
    assert r['full']['r3_minus_r4']['margin_mae']==.5
    assert r['leave_one_game_out']['metrics']['margin_rmse']['tied_within_1e_12']==1
    assert r['leave_one_date_out']=='UNAVAILABLE_SINGLE_DATE'
    rejections = 0
    def rejects(fn):
        nonlocal rejections
        try:
            fn()
        except ValueError:
            rejections += 1
        else:
            raise AssertionError('Invalid input accepted')
    rejects(lambda:diagnose([fixture[0]]))
    rejects(lambda:diagnose([fixture[0],fixture[0]]))
    rejects(lambda:diagnose([dict(fixture[0],opaque='bad'),fixture[1]]))
    bad = dict(fixture[0],r3=dict(fixture[0]['r3'],ml_brier=float('nan')))
    rejects(lambda:diagnose([bad,fixture[1]]))
    rejects(lambda:audit(database,files,source_raw,coverage_raw,baseline_raw+b' '))
    result['tests'] = {'repeatability':True,'baseline_exact_reproduction':True,
                       'additive_loss_reconciliations':4,'analytic_sensitivity_checks':4,
                       'negative_rejections':rejections,'database_unchanged':True}
    return result
