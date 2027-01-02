"""Fixed eleven-game December14 paired retrospective research diagnostics."""
import csv
import io
import json
import math
from pathlib import Path
import sqlite3
import statistics
from scripts.research.nba_dec14_outcome_coverage import audit as coverage, sha, score
from scripts.research.nba_november_retrospective import losses, summarize

SOURCE = '70b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95'
COVERAGE = '3375c742e2d2b1a41b38cab85f04929b8ab615f710029f41066b60f978a7e7be'
DEPS = {
    'nba_dec14_outcome_coverage.py': '5aa974eb1cfb394801c753638d7ba0554f490a700facf27c6058af007b1750e3',
    'nba_november_retrospective.py': 'e4870a5fab31dec9fdf582cd93683acc6eee178dcb72575f99ccb9261eb90b8c',
    'nba_november_outcome_coverage.py': 'b1d77db81366c88fa0ec1fe2a2bffe4564777079132fdc58ba5616635bffa13c',
}
FILES = {'features_r3.csv', 'forecasts_r3.csv', 'forecasts.csv'}
FIELDS = ('Model_Home_Margin', 'Predicted_Total', 'Structural_Home_Win_P')


def identity(r):
    return sha(json.dumps(tuple(r[k] for k in ('Date','Away','Home')), separators=(',',':')).encode())


def predictions(raw, ids):
    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    grouped = {}
    for r in rows:
        grouped.setdefault(identity(r), []).append(r)
    if len(rows) != 33 or set(grouped) != ids:
        raise ValueError('Forecast population mismatch')
    result = {}
    for cid, rr in grouped.items():
        if len(rr) != 3:
            raise ValueError('Expected three original market rows')
        pp = {tuple(float(r[f]) for f in FIELDS) for r in rr}
        if len(pp) != 1:
            raise ValueError('Inconsistent structural forecasts across market rows')
        pred = next(iter(pp))
        if not all(math.isfinite(v) for v in pred) or not 0 < pred[2] < 1:
            raise ValueError('Invalid forecast')
        result[cid] = pred
    return result


def evaluate(database, files, source_raw, coverage_raw):
    if set(files) != FILES or sha(source_raw) != SOURCE or sha(coverage_raw) != COVERAGE:
        raise ValueError('Manifest/whitelist mismatch')
    for name, pin in DEPS.items():
        if sha(Path(__file__).with_name(name).read_bytes()) != pin:
            raise ValueError('Research dependency mismatch')
    source = json.loads(source_raw)
    for name, raw in files.items():
        if sha(raw) != source['source_sha256'][name]:
            raise ValueError('Original forecast/identity hash mismatch')
    strict = coverage(database, files['features_r3.csv'], source_raw)
    admitted = json.loads(coverage_raw)
    if not strict['passed'] or strict['eligible_result_joins'] != 11:
        raise ValueError('Outcome coverage incomplete')
    if strict != {k:v for k,v in admitted.items() if k != 'tests'}:
        raise ValueError('Outcome admission drift')
    ids = {c['candidate_sha256'] for c in source['candidates']}
    preds = {m: predictions(files[n], ids) for m,n in
             (('r3','forecasts_r3.csv'),('r4','forecasts.csv'))}
    frames, raw_values = [], []
    con = sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA query_only=ON')
    try:
        for item in strict['candidate_manifest']:
            cid = item['opaque_game_sha256']
            rr = con.execute("SELECT away_score,home_score FROM official_game_results "
                             "WHERE sport='NBA' AND game_date=? AND espn_game_id=?",
                             (item['date'],item['espn_game_id'])).fetchall()
            if len(rr) != 1:
                raise ValueError('Result not unique')
            a,h = score(rr[0]['away_score']),score(rr[0]['home_score'])
            frames.append({'actual_margin':h-a,
                           **{m:losses(preds[m][cid],a,h) for m in ('r3','r4')}})
            raw_values.append((cid,a,h))
    finally:
        con.close()
    if len(frames) != 11 or sha(Path(database).read_bytes()) != strict['database_sha256']:
        raise ValueError('Population or database changed')
    overall = summarize(frames)
    # Independently aggregate errors directly from saved forecasts and final scores.
    checks = 0
    for model in ('r3','r4'):
        mm,tt,bb,ll = [],[],[],[]
        for cid,a,h in raw_values:
            m,t,p = preds[model][cid]
            mm.append(m-h+a);tt.append(t-h-a)
            y = int(h>a)
            bb.append(p*p-2*p*y+y)
            ll.append(-(y*math.log(p)+(1-y)*math.log1p(-p)))
        direct = {'margin_mae':sum(map(abs,mm))/11,'margin_rmse':math.sqrt(sum(x*x for x in mm)/11),
                  'margin_bias':sum(mm)/11,'total_mae':sum(map(abs,tt))/11,
                  'total_rmse':math.sqrt(sum(x*x for x in tt)/11),'total_bias':sum(tt)/11,
                  'ml_brier':sum(bb)/11,'ml_logloss':sum(ll)/11}
        for k,v in direct.items():
            if abs(v-overall['models'][model][k]) > 1e-12:
                raise AssertionError('Independent metric aggregation disagreement')
            checks += 1
    return {'evidence_class':'DEC14_FIXED_RETROSPECTIVE_UNCERTIFIED_OOS',
            'candidate_games':11,'included_games':11,'excluded_games':0,
            'exact_name_official_joins':11,'alias_exceptions':0,
            'source_manifest_sha256':SOURCE,'coverage_manifest_sha256':COVERAGE,
            'database_sha256':strict['database_sha256'],
            'source_sha256':{n:sha(b) for n,b in files.items()},'research_dependency_sha256':DEPS,
            'verified_original_receipts':strict['verified_original_receipts'],
            'overall':overall,'independent_metric_crosschecks':checks,
            'new_retrospective_evaluation_games':11,'new_certified_oos_games':0,
            'calibration_fit':False,'returns_kelly_actual_cash':'UNAVAILABLE','passed':True}


def validate(database, files, source_raw, coverage_raw):
    result = evaluate(database,files,source_raw,coverage_raw)
    if result != evaluate(database,files,source_raw,coverage_raw):
        raise AssertionError('Nonrepeatable result')
    expected = {'margin_mae':2.,'margin_mse':4.,'margin_bias':2.,'total_mae':4.,
                'total_mse':16.,'total_bias':4.,'ml_brier':.0625,'ml_logloss':-math.log(.75)}
    actual = losses((3.,205.,.75),100,101)
    assert all(abs(actual[k]-v)<1e-15 for k,v in expected.items())
    rejections = 0
    def rejects(fn):
        nonlocal rejections
        try:
            fn()
        except ValueError:
            rejections += 1
        else:
            raise AssertionError('Invalid input accepted')
    for p in (0.,1.,float('nan'),float('inf'),-.01,1.01):
        rejects(lambda p=p: losses((0.,200.,p),100,101))
    for pred in ((float('nan'),200.,.5),(0.,float('inf'),.5)):
        rejects(lambda pred=pred: losses(pred,100,101))
    rejects(lambda:evaluate(database,files,source_raw+b' ',coverage_raw))
    rejects(lambda:evaluate(database,files,source_raw,coverage_raw+b' '))
    for name in sorted(FILES):
        rejects(lambda name=name:evaluate(database,dict(files,**{name:files[name]+b' '}),source_raw,coverage_raw))
    ids = {c['candidate_sha256'] for c in json.loads(source_raw)['candidates']}
    rows = list(csv.DictReader(io.StringIO(files['forecasts.csv'].decode('utf-8-sig'))))
    def encoded(rr):
        out = io.StringIO();w = csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rr)
        return out.getvalue().encode()
    rejects(lambda:predictions(encoded(rows[:-1]),ids))
    bad = [dict(r) for r in rows];bad[0]['Model_Home_Margin'] = str(float(bad[0]['Model_Home_Margin'])+1)
    rejects(lambda:predictions(encoded(bad),ids))
    result['tests'] = {'repeatability':True,'analytical_loss_checks':8,'negative_rejections':rejections,
                       'independent_metric_checks':16,'database_unchanged':True}
    return result
