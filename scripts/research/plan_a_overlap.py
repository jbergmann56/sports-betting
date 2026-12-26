"""Market overlap and shadow method provenance only. No archived code is executed."""
import contextlib
import io
import json
from statistics import mean
from zipfile import ZipFile
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):
    import v15_snapshot_replay as r
out = {}
latest = {}
for run in r.report['runs']:
    with ZipFile(run['file']) as z:
        p=run['date']+'/run/scored/'
        data=r.table(z.read(p+'all_scored.csv'))
        week=z.read(p+'week8_all.csv')
        assert {s['model_package_sha256'] for s in r.table(week)}=={'88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0'}
        run['week8_sha256']=r.digest(week)
        latest[run['date']]=data
out['week8_members']=[d['week8_sha256'] for d in r.report['runs']]
out['replay_sha256']=r.digest(Path('replay.json').read_bytes())
models=['Day-0 Champion','Week 8 Structural','V15 Conditional Count']
for market in ['ML','PL','OU']:
    gaps={}; pushes={}; versions=set();n=0
    for d,data in latest.items():
        games={x['game'] for x in data if x['market']==market}
        for game in sorted(games):
            home=game.split(' @ ')[1]
            items=[x for x in data if x['game']==game and x['market']==market and
                   x['selection'].split()[0]==('Over' if market=='OU' else home) and x['p_win']]
            by_model=r.index(items,'model')
            assert set(by_model)==set(models[:3 if market=='OU' else 2])
            assert len({(x['line'],x['american_odds'],x['selection']) for x in items})==1
            n+=1
            for x in items:
                versions.add(x['forecast_version'])
                a=float(x['p_win']);b=float(x['p_push'])
                assert min(a,b)>=0 and a+b<=1+1e-10
                if x['model']!=models[0]:
                    gaps.setdefault(x['model'],[]).append(abs(a-float(by_model[models[0]]['p_win'])))
                    pushes.setdefault(x['model'],[]).append(abs(b-float(by_model[models[0]]['p_push'])))
    assert n==21
    out[market]=dict(n=n,versions=sorted(versions),mean_abs_win_gap={k:mean(v) for k,v in gaps.items()},
                     mean_abs_push_gap={k:mean(v) for k,v in pushes.items()})
# One Over side per game. Symmetric two-factor split of P(win)=(1-push)*conditional.
groups={True:[],False:[]}
for data in latest.values():
    for g in sorted({x['game'] for x in data if x['market']=='OU'}):
        sides=r.index([x for x in data if x['market']=='OU' and x['game']==g and x['selection']=='Over'],'model')
        groups[float(sides[models[0]]['line']).is_integer()].append(
            [(float(sides[k]['p_win']),float(sides[k]['p_push'])) for k in models])
assert [len(groups[t]) for t in (True,False)]==[10,11]
for integer,rows in groups.items():
    masses=[mean(x[i][1] for x in rows) for i in range(3)]
    assert all(m>0 if integer else m==0 for m in masses)
    block=dict(n=len(rows),mean_push=dict(zip(models,masses)))
    for i in (1,2):
        parts=[]
        for x in rows:
            (a,p),(b,q)=x[0],x[i]
            ca,cb=a/(1-p),b/(1-q)
            tie=(p-q)*(ca+cb)/2
            conditional=(cb-ca)*(1-(p+q)/2)
            r.diff([b-a],[tie+conditional])
            parts.append([b-a,tie,conditional,abs(b-a),abs(cb-ca)])
        block[models[i]]=dict(zip(['mean_delta','push_component','conditional_component','mae_vs_day0','conditional_mae_vs_day0'],map(mean,zip(*parts))))
    out['integer' if integer else 'half']=block
pins={
'NHL_FORWARD_VALIDATION_ADJUSTED_KELLY_SHADOW_FROZEN_20261029.zip':'d30fd82fce5b87602219f73be3e7cb23d6d0e16e0c97a1e466a684f53cb7da92',
'NHL_FORWARD_VALIDATION_AND_ADJUSTED_KELLY_EXECUTED_20261029.zip':'8f8f5dbce001696240c9ac813747b231c6316045daf27100061fbc4d437dc948',
'NHL_OCT29_FROZEN_CONTINUATION_CORRECTED_2026.zip':'a8dd6b52368b1589da6f6150110d5ff3a7eec753b357d59d8ff2b1e10b94354e',
'NHL_V15_JOINT_SCORE_ML_PL_RESEARCH_2026_10_27.zip':'744d8c91593d95b0f15c5fcbed5a01dd5b4544f09aa9661da2d5be1c10fe4f99'}
for name,pin in pins.items():
    assert r.digest(Path(name).read_bytes())==pin
s,e,o,j=map(ZipFile,pins)
a=json.loads(s.read('NHL_OCT29_POSTERIOR_SHADOW_PREGAME_FREEZE.json'))
m=json.loads(o.read('FREEZE_2026_10_29_V2/FREEZE_ATTESTATION.json'))
u=json.loads(s.read('NHL_FORWARD_VALIDATION_MANIFEST.json'))
ledger=o.read('SCORED_2026_10_29_V2/ALL_MARKET_RESEARCH_LEDGER.csv')
assert a['original_oct29_quote_frozen_sha256']==m['frozen_ledger_sha256']==r.digest(ledger)
assert len(r.table(ledger))==m['n_contracts']==198
assert m['registered_at_utc']<u['created']<a['registered_at_utc']<a['first_game_start_utc']==m['earliest_start_utc']
assert not a['adjusted_kelly_certified'] and not a['quote_original_book_timestamp_verified']
assert len(a['shadow_files_sha256'])==4
for name,pin in a['shadow_files_sha256'].items():
    assert r.digest(s.read(name))==r.digest(e.read(name))==pin
assert r.digest(s.read('SOURCE/run.py'))==r.digest(e.read('SOURCE/run.py'))==a['code_sha256']
assert b'from portfolio_kelly import' in s.read('SOURCE/run.py')
assert not any(n.endswith('portfolio_kelly.py') for z in (s,e,o,j) for n in z.namelist())
assert len(r.table(s.read('NHL_JOINT_KELLY_POSTERIOR_SHADOW.csv')))==14
metrics=json.loads(s.read('NHL_PORTFOLIO_RESEARCH_METRICS.json'))
assert metrics['scenarios']==2500 and metrics['candidates']==14 and not metrics['certified_adjusted_kelly']
out['shadow']=dict(archives=pins,model=a['model_id'],registered=a['registered_at_utc'],
   cutoff=a['posterior_input_date_cutoff'],first=a['first_game_start_utc'],members=a['shadow_files_sha256'],
   code=a['code_sha256'],ledger=r.digest(ledger),scenarios=metrics['scenarios'],solver_in_archives=False,
   source_hashes={n:r.digest(z.read(n)) for z,n in [(j,'code/v15_joint_score_challenger.py'),
    (s,'NHL_PORTFOLIO_RESEARCH_METRICS.json'),(s,'NHL_FORWARD_VALIDATION_MANIFEST.json'),
    (o,'FREEZE_2026_10_29_V2/FREEZE_ATTESTATION.json'),(s,'NHL_OCT29_POSTERIOR_SHADOW_PREGAME_FREEZE.json')]})
print(json.dumps(out,sort_keys=True,indent=2))
