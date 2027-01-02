"""Run with Python 3.12 in the private archive directory. Outputs aggregate JSON only."""
import csv
import hashlib
import io
import json
import math
import struct
from itertools import permutations
import zipfile
from datetime import datetime
from pathlib import Path
from statistics import mean

if not __debug__:
    raise RuntimeError("Run without -O")
PINS = {
    "NHL_POST_DEC05_RUN_EVIDENCE_2026-12-06_to_10.zip": "af27aaf8e37191e5322386473f5496abcf6cc5f9e30401864bd37bc4d7b68f5f",
    "NHL_RUN_EVIDENCE_2026-12-11_12.zip": "edb3865a060a70d07014c72c202ee927b99c6367f91d133ff1b7104b71574de1",
    "NHL_RUN_EVIDENCE_2026-12-12_UPDATED.zip": "0c453375630f7493179b942963522fc60e3ead68fe9b28a8c77dd635db23e5ba",
    "NHL_RUN_EVIDENCE_2026-12-13.zip": "31a4465b7202cde28f5ebd38f8bc65f524bd675aef575f6a10d2af627d912be3",
}
V15 = 'NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22'
MODEL = '88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff'
KEYS = ('raw10_env scoring_accel home_match_env away_match_env srs_sum abs_srs_diff '
        'rest_diff b2b_count week1_7 postseason market_total_line market_no_vig_over_p').split()
digest = lambda b: hashlib.sha256(b).hexdigest()
table = lambda b: list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
for name, pin in PINS.items():
    assert digest(Path(name).read_bytes()) == pin
report = dict(archives=PINS, authority={}, runs=[], tolerance=1e-10, release=V15)
with zipfile.ZipFile(next(iter(PINS))) as parent:
    bundle = parent.read('authority/NHL_BETSHEET_AUTHORITY_V11.zip')
report['authority_sha256'] = digest(bundle)
with zipfile.ZipFile(io.BytesIO(bundle)) as w:
    def source(path):
        data = w.read('NHL_BETSHEET_AUTHORITY_V11/'+path)
        report['authority'][path] = digest(data)
        return data
    model = source('models/NHL_OU_CONDITIONAL_COUNT_V6.joblib')
    priors = table(source('models/PRIOR_SRS_FROZEN.csv'))
    source('pipeline/score.py')
    source('pipeline/grand_salami.py')
assert len(priors)==32
assert {r['prior_version'] for r in priors}=={'NHL-2026-27-PRIOR-V1-2026-10-07'}
prior = {r['team_abbr']:float(r['srs']) for r in priors}
# Fixed layout for this single SHA only. No unpickling or execution of archive code.
assert digest(model)==MODEL and V15.encode() in model
assert all(k.encode() in model[2180:] for k in KEYS)
center, scale, beta = [struct.unpack_from('<12d',model,i) for i in (992,1312,2032)]
intercept = struct.unpack_from('<d',model,model.index(b'C\x08',model.index(b'intercept_'))+2)[0]

def predict(x):
    assert len(x)==12 and all(map(math.isfinite,x))
    return math.exp(intercept+sum(b*(v-c)/s for v,c,s,b in zip(x,center,scale,beta)))

def probs(mu,line):
    # Direct Poisson recurrence, integer equality retained separately.
    mass = math.exp(-mu)
    under = 0.
    for k in range(math.ceil(line)):
        under += mass
        mass *= mu/(k+1)
    push = mass if line==int(line) else 0.
    over = 1-under-push
    assert min(over,under,push)>=0
    return {'Over':(over,push,under),'Under':(under,push,over)}

def implied(x):
    return 100/(100+x) if x>0 else -x/(100-x)

def features(b,r,ratings):
    v=lambda k:float(r[k])
    env=lambda n:sum(v(t+'_'+stat+'_last'+str(n)) for t in ['home','away'] for stat in ['gf','ga'])/2
    a,h=ratings[b['away']],ratings[b['home']]
    o,u=[implied(b[q]['total_price']) for q in ('quote_away','quote_home')]
    return [env(10),env(5)-env(10),(v('home_gf_last10')+v('away_ga_last10'))/2,
            (v('away_gf_last10')+v('home_ga_last10'))/2,h+a,abs(h-a),
            v('home_days_since_game')-v('away_days_since_game'),
            v('home_back_to_back')+v('away_back_to_back'),0,0,b['quote_away']['total_line'],o/(o+u)]

def index(rows,key):
    d={r[key]:r for r in rows}
    assert len(d)==len(rows)
    return d

def diff(v,w):
    assert len(v)==len(w)
    errors=[abs(float(a)-float(b)) for a,b in zip(v,w)]
    assert all(e<=1e-10 for e in errors),errors
    return max(errors)

vectors=[]
snapshots=[]
for file in list(PINS)[1:]:
    z=zipfile.ZipFile(file)
    for root in sorted(n.split('/')[0] for n in z.namelist() if n.endswith('/daily_receipt.json')):
        pins={}
        def read(path):
            data=z.read(root+'/'+path)
            pins[path]=digest(data)
            return data
        j=lambda p:json.loads(read(p+'.json'))
        rows=lambda p:table(read('run/scored/'+p+'.csv'))
        receipt=j('daily_receipt')
        intake=j('intake/receipt')
        board=index(j('intake/board'),'game_id')
        state=j('run/asof/state_receipt')
        audit=j('run/scored/audit')
        assert receipt['intake']==intake and receipt['date']==root==state['cutoff_exclusive']
        assert pins['run/scored/audit.json']==receipt['outputs']['audit.json']
        assert pins['intake/board.json']==intake['normalized_sha256']
        assert digest(read('intake/raw.json'))==intake['raw_sha256']
        assert not intake['observed_utc'] and not intake['schedule_coverage_certified']
        assert not state['coverage_certified'] and not state['official_ids_present']
        assert audit['v15_artifact_sha256']==MODEL
        minutes=(min(datetime.fromisoformat(b['start_utc']) for b in board.values())
                 -datetime.fromisoformat(receipt['started_utc'])).total_seconds()/60
        assert minutes>0
        pre=index(rows('pregame_features'),'event_id')
        frozen=index(rows('v15_features'),'game')
        saved=rows('v15_all')
        assert set(pre)==set(board)==set(frozen)=={s['game_id'] for s in saved}
        assert len(saved)==2*len(board)==2*audit['games']
        d=dict(file=file,date=root,started_utc=receipt['started_utc'],lead_minutes=minutes,
               games=len(board),history_games=state['games'],members=pins)
        vectors.append({})
        result={}
        ef=[]; em=[]; ep=[]
        for gid,b in board.items():
            r=pre[gid]
            assert r['feature_cutoff_exclusive']==root and r['rating_feature_regime']=='WEEK8_CURRENT_SRS'
            assert all('2000-01-01'<r[t+'_history_through']<root for t in ['home','away'])
            assert r['game_type']=='R' and int(r['analysis_week'])>=8
            x=features(b,r,prior)
            ef.append(diff(x,[frozen[gid][k] for k in KEYS]))
            vectors[-1][gid] = x
            mu=predict(x)
            current={b[t]:float(r[t+'_pregame_srs']) for t in ['home','away']}
            alt=predict(features(b,r,current))
            sides=index([s for s in saved if s['game_id']==gid],'selection')
            assert set(sides)=={'Over','Under'}
            assert b['quote_home']['total_line']==x[-2]
            for side,s in sides.items():
                assert s['model_version']==V15 and float(s['line'])==x[-2] and s['date']==root
                em.append(diff([mu],[s['expected_goals']]))
                ep.append(diff(probs(mu,x[-2])[side],[s['model_p_'+k] for k in ['win','push','loss']]))
            result[gid]=(mu,alt,x[-2])
        snapshots.append(result)
        mu,alt,market=map(sum,zip(*result.values()))
        d.update(v15=mu,current_srs_only=alt,market_sum=market,max_errors=[max(ef),max(em),max(ep)],
                 integer_lines=sum(l==int(l) for _,_,l in result.values()))
        allrows=rows('all_scored')
        d['numeric_sides']={m:{n:sum(1 for s in allrows if s['market']==m and s['model']==n and s['p_win'])
                              for n in ['Day-0 Champion','Week 8 Structural','V15 Conditional Count']}
                             for m in ['ML','PL','OU']}
        gs=j('run/scored/gs_audit')
        totals=index([s for s in allrows if s['market']=='GS Total'],'selection')
        if totals:
            spec=j('run/scored/gs_spec')
            assert gs['spec_sha256']==pins['run/scored/gs_spec.json']
            assert sorted(gs['game_ids'])==sorted(spec['game_ids'])==sorted(board)
            assert spec['full_slate_confirmed'] and spec['all_games_official_required']
            diff([mu],[gs['expected_goals']])
            quotes=index([q for q in spec['contracts'] if q['market']=='GS Total'],'selection')
            assert set(totals)==set(quotes)=={'Over','Under'}
            line=quotes['Over']['line']
            errors=[]
            for side,s in totals.items():
                assert float(s['line'])==line==quotes[side]['line']
                assert s['forecast_version']=='V15-INDEPENDENT-POISSON'
                errors.append(diff(probs(mu,line)[side][:2],[s['p_win'],s['p_push']]))
            d['GS']=dict(line=line,max_error=max(errors),over_v15=probs(mu,line)['Over'][0],
                         over_sum=probs(market,line)['Over'][0],over_current_srs=probs(alt,line)['Over'][0])
        else:
            assert gs['status']=='NOT_OFFERED_OR_NOT_SUPPLIED'
        report['runs'].append(d)
    z.close()
early,late=snapshots[1:3]
assert set(early)<set(late) and len(early)==11 and len(late)==13
new=sum(late[g][0] for g in sorted(set(late)-set(early)))
changed=sum(late[g][0]-early[g][0] for g in early)
diff([new+changed],[sum(v[0] for v in late.values())-sum(v[0] for v in early.values())])
unique={g:v for run in snapshots for g,v in run.items()}
assert len(unique)==21 and len(snapshots)==4
report['revision']=dict(added=new,shared_change=changed,shared_line_changes=sum(early[g][2]!=late[g][2] for g in early),
    changed_means=sum(abs(early[g][0]-late[g][0])>1e-10 for g in early))
report['unique_games']=len(unique)
report['srs_sensitivity_latest']=dict(mean_abs=mean(abs(u-v) for u,v,_ in unique.values()),
                                     max_abs=max(abs(u-v) for u,v,_ in unique.values()))
# Exploratory, post-replay attribution. Average over every input-group order.
groups = {'scoring':range(4), 'ratings_rest_flags':range(4,10), 'line':[10], 'no_vig':[11]}
parts = {k:[] for k in groups}
for gid in early:
    x,y = vectors[1][gid], vectors[2][gid]
    for order in permutations(groups):
        tmp = x.copy()
        for name in order:
            old=predict(tmp)
            for j in groups[name]:
                tmp[j]=y[j]
            parts[name].append(predict(tmp)-old)
attr={k:math.fsum(v)/24 for k,v in parts.items()}
diff([sum(attr.values())],[changed])
report['shared_decomposition'] = attr
report['shared_input_changes'] = {k:sum(any(abs(vectors[1][gid][j]-vectors[2][gid][j])>1e-10
                                            for j in ix) for gid in early) for k,ix in groups.items()}
print(json.dumps(report,sort_keys=True,indent=2))
