"""Read-only NHL Plan A retrospective. Run from a private inputs directory, print JSON."""
from pathlib import Path
from collections import defaultdict
import csv
import datetime as dt
import hashlib
import io
import json
import math
import zipfile

import numpy as np
from scipy.stats import poisson

if not __debug__:
    raise RuntimeError("Checks required")
ROOT = Path(__file__).resolve().parents[2]
D = '2026-12-19'
OLD = ROOT / 'docs/research/results/2026-12-19-nhl-plan-a-market-calibration.json'
BASE = ROOT / 'docs/research/results/2026-12-19-nhl-plan-a-expansion-input.json'
PINS = {}


def pinned(path, digest):
    b = Path(path).read_bytes()
    assert hashlib.sha256(b).hexdigest() == digest, path
    PINS[Path(path).name] = digest
    return b


def readcsv(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))


def loss(p, y):
    assert len(p) == 3 and min(p) >= 0 and abs(sum(p)-1) < 1e-10
    assert y in (0, 1, 2) and p[y] > 0
    brier = math.fsum((v-int(i == y))**2 for i, v in enumerate(p))
    assert abs(brier-(1-2*p[y]+sum(q*q for q in p))) < 1e-10
    return np.array([brier, -math.log(p[y])])


def result(m, a, h, line):
    assert type(a) is type(h) is int and a != h and min(a, h) >= 0
    margin = (a+h-line if m == 'OU' else a-h+(line or 0))
    return 0 if margin > 0 else 2 if margin < 0 else 1


def pois(mu, line):
    return [poisson.sf(math.floor(line), mu), poisson.pmf(line, mu)
            if line % 1 == 0 else 0, poisson.cdf(math.ceil(line)-1, mu)]


def ci(deltas, blocks):
    # Equal weight per observation, resample whole clusters including their sizes.
    blocks = np.asarray(blocks)
    deltas = np.asarray(deltas)
    assert len(deltas) == len(blocks)
    parts = [deltas[blocks == k] for k in sorted(set(blocks))]
    draws = np.random.default_rng(20261219).integers(len(parts), size=(10000, len(parts)))
    totals = np.array([p.sum(axis=0) for p in parts])[draws].sum(axis=1)
    counts = np.array([len(p) for p in parts])[draws].sum(axis=1)
    return {'blocks': len(parts), 'delta': deltas.mean(axis=0),
            'nominal_95': np.quantile(totals / counts[:, None], [.025, .975], axis=0)}


def evaluate(obs):
    by = defaultdict(dict)
    for x in obs:
        key = x['date'], x['game']
        m, model = x['market'], x['model']
        y = result(m, x['away_goals'], x['home_goals'], x['line'])
        p = [x[k] for k in ('p_win', 'p_push', 'p_loss')]
        score = loss(p, y)
        assert key not in by[m, model]
        if 'brier_3way' in x:
            assert max(abs(score-[x['brier_3way'], x['log_loss_3way']])) < 1e-12
        by[m, model][key] = (score, y, x['line'], p)
    output = {}
    for (m, model), scores in sorted(by.items()):
        baseline = by[m, 'Day-0 Champion']
        assert baseline.keys() == scores.keys()
        for k in scores:
            assert scores[k][1:3] == baseline[k][1:3]
        def subset(keys):
            pairs = np.array([scores[k][0] for k in keys])
            diff = pairs - np.array([baseline[k][0] for k in keys])
            return {'n': len(keys), 'mean': pairs.mean(0), 'delta': diff.mean(0)}
        keys = sorted(scores)
        diff = np.array([scores[k][0]-baseline[k][0] for k in keys])
        vals = dict(full=subset(keys), prior=subset([k for k in keys if k[0] != D]),
                    new=subset([k for k in keys if k[0] == D]),
                    probability_mean=np.mean([scores[k][3] for k in keys], axis=0),
                    observed=np.mean([np.eye(3)[scores[k][1]] for k in keys], axis=0),
                    date_bootstrap=ci(diff, [k[0] for k in keys]),
                    leave_date_out={d: subset([k for k in keys if k[0] != d])['delta']
                                    for d in sorted(set(k[0] for k in keys))})
        if m == 'OU':
            vals['exclude_push'] = subset([k for k in keys if scores[k][1] != 1])
            vals['lines'] = {str(l): subset([k for k in keys if scores[k][2] == l])
                             for l in sorted(set(x[2] for x in scores.values()))}
        output[m+' '+model] = vals
    assert len(by) == 7
    return output


def verify_inputs():
    old = json.loads(pinned(OLD, '85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16'))
    source = json.loads(pinned(BASE,'364e6f4af3cc93b5b4b0ad77307df0582df4308fa241f3c6820e02e10d06deb2'))
    slate = source['slate']
    assert len({r['id'] for r in slate}) == len(slate) == 9
    ext = {r['game']: r for r in slate}
    assert len(ext) == 9
    assert all((r['goals'] is None and r['status']=='PENDING') if r['game']=='SJS @ VAN'
               else r['status']=='FINAL' and len(r['goals'])==2 for r in slate)
    finals = {(r['date'], r['game']): [r['away_goals'], r['home_goals']]
              for r in old['official_outcomes']['games']}
    finals.update({(D, r['game']): r['goals'] for r in slate if r['status'] == 'FINAL'})
    assert len(finals) == 29 and (D,'SJS @ VAN') not in finals
    releases = {(r['market'],r['model']):r['forecast_version'] for r in old['releases']}
    pending=[]
    observed, gs, point, vintages = [], {}, {}, []
    oldref = {(r['date'], r['game'], r['market'], r['model']):r for r in old['observations']}
    for rec in old['source_records']+[source]:
        date = rec['date']
        z = zipfile.ZipFile(io.BytesIO(pinned(rec['archive'], rec['archive_sha256'])))
        prefix = date+('/daily/' if date == D else '/')
        def get(name):
            return z.read(prefix+name)
        def rows(name):
            return readcsv(get('run/scored/'+name+'.csv'))
        receipt = json.loads(get('daily_receipt.json'))
        assert not receipt['live_certified'] and not receipt['intake']['observed_utc']
        start = dt.datetime.fromisoformat(receipt['started_utc'])
        table = rows('all_scored')
        assert all(r['date']==date for r in rows('pregame_features'))
        game = {r['game'] for r in table if r['market']=='ML'}
        assert all(start < dt.datetime.fromisoformat(r['start_utc'])
                   for r in table if r['market']=='ML')
        if date == D:
            assert game == set(ext)
            for r in table:
                if r['market'] != 'ML':
                    continue
                scheduled = dt.datetime.fromisoformat(ext[r['game']]['start_utc'])
                assert start < scheduled
                assert (dt.datetime.fromisoformat(r['start_utc'])-scheduled).total_seconds() == 480
            chronology = rows('chronology_features')
        pre = {r['away']+' @ '+r['home']:r for r in rows('pregame_features')}
        v15 = {r['game']:r for r in rows('v15_all') if r['selection']=='Over'}
        spec = json.loads(get('run/scored/gs_spec.json'))
        assert spec['quote_status']=='USER_PASTED_UNAUTHENTICATED'
        assert game == pre.keys() == v15.keys()
        assert {r['event_id'] for r in pre.values()} == set(spec['game_ids'])
        assert all(r['feature_cutoff_exclusive']==date and
                   max(r['away_history_through'], r['home_history_through']) < date for r in pre.values())
        for g in sorted(game):
            point[date,g] = float(v15[g]['expected_goals'])
        for r in table:
            g,m,mo = r['game'],r['market'],r['model']
            if (m,mo) not in releases or r['selection'].split()[0] != ('Over' if m=='OU' else g.split()[0]):
                continue
            assert r['forecast_version'] == releases[m,mo]
            line = float(r['line']) if m != 'ML' else None
            p, u = float(r['p_win']), float(r['p_push'])
            if mo.startswith('V15'):
                assert max(abs(np.array(pois(point[date,g],line))-[p,u,1-p-u])) < 1e-11
            if date != D:
                o=oldref[date,g,m,mo]
                assert (o['line'],o['selection'])==(line,r['selection'])
                assert abs(o['p_win']-p)+abs(o['p_push']-u)<1e-12
                observed.append(o)
            elif (date,g) in finals:
                a,h = finals[date,g]
                observed.append(dict(date=date,game=g,market=m,model=mo,line=line,
                                     p_win=p,p_push=u,p_loss=1-p-u,away_goals=a,home_goals=h))
            else:
                pending.append((m,mo,[p,u,1-p-u],line))
        gm = sum(point[date,g] for g in sorted(game))
        ref = sum(float(v15[g]['line']) for g in game)
        line, = [r['line'] for r in spec['contracts'] if r['selection']=='Over']
        assert abs(gm-json.loads(get('run/scored/gs_audit.json'))['expected_goals'])<1e-10
        x = dict(n=len(game), recorded_line=line, market_sum=ref, v15_mean=gm,
                 prospective=False, status='incomplete')
        if all((date,g) in finals for g in game):
            total = sum(sum(finals[date,g]) for g in game)
            y = 0 if total>line else 2 if total<line else 1
            x.update(goals=total, status='descriptive only', v15=loss(pois(gm,line),y),
                     control=loss(pois(ref,line),y))
        gs[date] = x
        vintages.append((date, start.isoformat(),len(game)))
    assert len(observed)==203 and len(oldref)==147
    return observed, ext, finals, point, gs, chronology, vintages, pending


def publishers(obs, ext, finals, point):
    ml, goals = defaultdict(list), defaultdict(list)
    for game, r in sorted(ext.items()):
        k = D, game
        if k not in finals:
            continue
        a, h = finals[k]
        values = {x['model']: x['p_loss'] for x in obs
                  if x['date']==D and x['game']==game and x['market']=='ML'}
        for pub in ('momentum','puckcast'):
            values[pub]=r[pub][0]
        assert len(values)==4
        for name,q in values.items():
            ml[name].append([(q-(h>a))**2, -math.log(q if h>a else 1-q), q, int(h>a)])
        if r['puckcast'][1] is None:
            assert game == 'STL @ WSH'
            continue
        for name,mu in [('V15',point[k]),('PuckCast',r['puckcast'][1]),('MomentumNHL',r['momentum'][1])]:
            goals[name].append([abs(mu-a-h),mu-a-h])
    assert all(len(q)==8 for q in ml.values()) and all(len(q)==7 for q in goals.values())
    assert np.allclose(np.mean(ml['puckcast'],0)[:2],[.242283,.676257],atol=5.1e-7,rtol=0)
    assert np.allclose(np.mean(ml['momentum'],0)[:2],[.224921,.641864],atol=5.1e-7,rtol=0)
    return dict(binary_home_brier_log_forecast_actual={k:np.mean(v,0) for k,v in ml.items()},
                paired_goals_mae_bias={k:np.mean(v,0) for k,v in goals.items()})


def strength(chronology, finals):
    # Recreate the archived prior-5 goal-difference normal equations. Never insert
    # any score into the training state until all predictions for its date exist.
    by_date, prior = defaultdict(list), {}
    for r in chronology:
        assert r['feature_cutoff_exclusive']==r['date']
        for side in ['away','home']:
            assert r[side+'_history_through'] < r['date']
            t=r[side]
            u=float(r[side+'_prior_season_srs'])
            assert prior.setdefault(t,u)==u
        by_date[r['date']].append(r)
    idx={s:i for i,s in enumerate(sorted(prior))}
    assert len(idx)==32 and len(chronology)==575
    base=np.array([prior[s] for s in idx])
    base-=base.mean()
    keys=['current','half14','half28']
    L={k:np.zeros((32,32)) for k in keys}
    b={k:np.zeros(32) for k in keys}
    variants=keys+['prior','blend50']
    forecast, results = {}, []
    last=None
    residuals=defaultdict(list)
    training=0
    maxdiff=0
    for day, games in sorted(by_date.items()):
        now=dt.date.fromisoformat(day)
        dif=(now-last).days if last else 0
        last=now
        ratings={'prior':base}
        for key in keys:
            if key!='current':
                decay=2**(-dif/int(key[4:]))
                L[key]*=decay
                b[key]*=decay
            rating=np.linalg.solve(L[key]+5*np.eye(32),b[key]+5*base)
            ratings[key]=rating-rating.mean()
        ratings['blend50']=(ratings['current']+base)/2
        for r in games:
            a,h=idx[r['away']],idx[r['home']]
            k=(day,r['away']+' @ '+r['home'])
            assert k not in forecast
            forecast[k]={v:(float(ratings[v][a]),float(ratings[v][h])) for v in variants}
            err=max(abs(float(r[s+'_pregame_srs'])-ratings['current'][idx[r[s]]]) for s in ('away','home'))
            maxdiff=max(maxdiff,err)
            if day == D and k not in finals:
                continue
            x,y=finals[k] if day==D else [int(float(r[s+'_goals'])) for s in ('away','home')]
            if k in finals:
                assert [x,y]==finals[k]
            if int(r['season_week'])>=8:
                results.append((day,(now-dt.date(2026,9,29)).days//7))
                for v in variants:
                    pred=ratings[v][h]-ratings[v][a]
                    residuals[v].append(pred-(y-x))
        if day==D:
            break
        for r in games:
            a,h=idx[r['away']],idx[r['home']]
            row=np.zeros(32)
            row[a],row[h]=-1,1
            for key in keys:
                L[key]+=np.outer(row,row)
                b[key]+=row*(float(r['home_goals'])-float(r['away_goals']))
            training+=1
    assert maxdiff < 1e-12 and training==566
    weeks=[q[1] for q in results]
    def score(v):
        err=np.array(residuals[v])
        return np.column_stack([abs(err),err**2])
    table={}
    for v in variants:
        delta=score(v)-score('current')
        table[v]=dict(mae_mse=score(v).mean(0),paired=ci(delta,weeks),
                      by_week_mae={str(w+1):score(v)[np.array(weeks)==w,0].mean() for w in sorted(set(weeks))})
    return forecast,dict(n=len(weeks),max_rating_error=maxdiff,range=[results[0][0],results[-1][0]],models=table)


def v15_sensitivity(changes, point, finals):
    import joblib
    model=joblib.load(io.BytesIO(pinned('NHL_OU_CONDITIONAL_COUNT_V6.joblib',
        '88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff')))
    assert model['ou_authority_id']=='NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22'
    rows=[]
    for rec in json.loads(OLD.read_bytes())['source_records']+[json.loads(BASE.read_bytes())]:
        d=rec['date']
        z=zipfile.ZipFile(io.BytesIO(pinned(rec['archive'],rec['archive_sha256'])))
        prefix=d+('/daily/' if d==D else '/')+'run/scored/'
        meta=readcsv(z.read(prefix+'pregame_features.csv'))
        games={r['event_id']:(d,r['away']+' @ '+r['home']) for r in meta}
        for r in meta:
            k=games[r['event_id']]
            assert np.allclose(changes[k]['current'],[float(r[s+'_pregame_srs']) for s in
                                                      ('away','home')],atol=1e-10,rtol=0)
        for r in readcsv(z.read(prefix+'v15_features.csv')):
            rows.append((games[r['game']],r))
    assert len(rows)==len({k for k,r in rows})==30
    features=model['feature_names']
    scores={}
    for v in ['frozen','current','blend50','half14','half28']:
        X=[]
        for k,r in rows:
            x={f:float(r[f]) for f in features}
            if v!='frozen':
                a,h=changes[k][v]
                x.update(srs_sum=a+h,abs_srs_diff=abs(h-a))
            X.append([x[f] for f in features])
        mu=model['pipeline'].predict(np.array(X))
        if v=='frozen':
            maxerr=max(abs(z-point[k]) for (k,r),z in zip(rows,mu))
            assert maxerr<1e-10
        sample=[]
        for (k,r),m in zip(rows,mu):
            if k not in finals:
                continue
            a,h=finals[k]
            line=float(r['market_total_line'])
            y=result('OU',a,h,line)
            sample.append((k[0],y,loss(pois(m,line),y),abs(m-a-h)))
        scores[v]=sample
    out={}
    for v,s in scores.items():
        mat=np.array([i[2] for i in s])
        out[v]=dict(n=len(s),mean=mat.mean(0),mae=np.mean([i[3] for i in s]),
                    omit_push=mat[[i[1]!=1 for i in s]].mean(0),
                    paired=ci(mat-np.array([i[2] for i in scores['frozen']]),[i[0] for i in s]))
    return dict(max_replay_error=maxerr,models=out)


def member(z, name, digest):
    raw=z.read(name)
    assert hashlib.sha256(raw).hexdigest()==digest
    PINS[name]=digest
    return raw


def dependence(outer):
    inner=zipfile.ZipFile(io.BytesIO(outer.read(
        'Reproduction_Sources/NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip')))
    rows=readcsv(member(inner,'NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv',
        'ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12'))
    db={r['game_id']:r for r in rows}
    assert len(db)==len(rows)
    manual=readcsv(pinned('NHL_GS_Matched_2026-12-18.csv',
        '33b86b7ced7a279e000a1efd4f5f56a3fcfcb8c2ee4dbe9c6735b3d0ded10923'))
    samples=[]
    seen=set()
    matches=defaultdict(int)
    for r in sorted(manual,key=lambda x:x['date']):
        date=r['date']
        assert r['price_eligibility']=='BLOCKED'
        games=[db[k] for k in r['game_ids'].split('|')]
        assert len(games)==int(r['games']) and len(games)>1
        assert sum(int(float(x['total_goals'])) for x in games)==int(float(r['actual_goals']))
        for f in ['day0_total_line','total_line']:
            if all(x[f] for x in games):
                matches[f+'_complete']+=1
                matches[f]+=sum(float(x[f]) for x in games)==float(r['game_line_sum'])
        for x in games:
            assert x['date']==date and x['game_type']=='R' and x['game_id'] not in seen
            assert max(x['away_history_through'],x['home_history_through'])<date
            seen.add(x['game_id'])
        season,={int(x['season_end']) for x in games}
        if season>=2025:
            continue  # protect holdout, no performance analysis
        e=np.array([float(x['total_goals'])-float(x['day0_structural_total_forecast'])
                    for x in games])
        samples.append((season,dt.date.fromisoformat(date).isocalendar()[:2],e))
    assert len(seen)==581 and len(set(x['date'] for x in manual))==len(manual)==78
    def moment(s):
        # Raw errors. Compare squared slate error against sum of squared game errors.
        weeks=defaultdict(lambda:np.zeros(2))
        for _,wk,e in s:
            weeks[wk]+=[e.sum()**2,e@e]
        arr=np.array(list(weeks.values()))
        draws=np.random.default_rng(20261219).integers(len(arr),size=(10000,len(arr)))
        totals=arr[draws].sum(axis=1)
        a,b=arr.sum(0)
        return dict(dates=len(s),games=sum(len(e) for _,_,e in s),weeks=len(arr),
                    ratio=a/b,nominal_95=np.quantile(totals[:,0]/totals[:,1],[.025,.975]))
    return dict(joined_dates=len(manual),joined_games=len(seen),line_sum_matches=dict(matches),
                eligible=0,development=moment(samples),
                season={str(t):moment([s for s in samples if s[0]==t])
                        for t in sorted(set(x[0] for x in samples))})


def solver_audit(outer):
    # Reviewed, exact pinned historical research function. Only synthetic returns.
    raw=member(outer,'Reproduction_Sources/nhl_joint_portfolio.py',
        'f8104117f94cd4f1305ad46783f0b1fffcc32336daa263a695c7a9cd5717fb10')
    ns={'__name__':'frozen_joint_audit'}
    exec(compile(raw,'nhl_joint_portfolio.py','exec'),ns)
    solve=ns['adjusted_joint_kelly']
    bad=[None,np.zeros(1000),np.zeros((999,1)),np.zeros((1000,0)),
         np.full((1000,1),np.nan),np.full((1000,1),np.inf)]
    for x in bad:
        try:
            solve(x)
        except ValueError:
            continue
        raise AssertionError('accepted malformed draws')
    single=np.repeat([1.,-1.],[550,450])[:,None]
    independent=np.repeat([[1.,1.],[1.,-1.],[-1.,1.],[-1.,-1.]],
                          np.array([121,99,99,81])*3,axis=0)
    cases={'single':single,'duplicate':np.hstack([single,single]),
           'pushes':np.vstack([single,np.zeros((400,1))]),'negative':-single,
           'independent':independent,'opposite':np.hstack([single,-single])}
    # Use net +/-1 only for joint binary examples. Unequal marginals test permutation.
    cases['asymmetric']=np.repeat([[1.,1.],[1.,-1.],[-1.,1.],[-1.,-1.]],
                                  [330,220,270,180],axis=0)
    ans={}
    for name,x in cases.items():
        w=solve(x)
        wealth=1+x@w
        grad=(x/wealth[:,None]).mean(0)
        # Concavity gives a global log-growth gap bound over the unit simplex.
        gap=max(0.,max(grad))-w@grad
        assert min(w)>=0 and sum(w)<1 and min(wealth)>0 and gap<2e-5
        ans[name]=dict(weights=w,gap=gap)
    for name,expected in [('single',.1),('pushes',.1),('duplicate',.1),('negative',0.)]:
        assert abs(sum(ans[name]['weights'])-expected)<2e-5
    assert abs(-np.diff(ans['opposite']['weights'])[0]-.1)<2e-5
    x=cases['asymmetric']
    assert np.allclose(solve(x[::-1,::-1])[::-1],ans['asymmetric']['weights'],atol=1e-6)
    return dict(synthetic=ans,rejected=len(bad),approved_source_verified=False,
                posterior_calibrated=False,authorized=False)


def bounds(pending, metrics):
    by={m+' '+mo:(p,line) for m,mo,p,line in pending}
    assert len(by)==len(pending)==7
    out={}
    for name,(p,line) in by.items():
        if 'Champion' in name:
            continue
        q,l=by[name.split()[0]+' Day-0 Champion']
        assert l==line and (l is None or l%1==.5)
        base=metrics[name]['full']
        n=base['n']
        out[name]={side:(n*np.asarray(base['delta'])+loss(p,y)-loss(q,y))/(n+1)
                   for side,y in [('away_or_over_wins',0),('away_or_over_loses',2)]}
    return out



def totals_components(obs):
    # Factor a three-way likelihood into push status and side conditional on a decision.
    by=defaultdict(dict)
    for x in obs:
        if x['market']!='OU':
            continue
        key=x['date'],x['game']
        y=result('OU',x['away_goals'],x['home_goals'],x['line'])
        u=x['p_push']
        base=-math.log(u if y==1 else 1-u)
        side=0 if y==1 else -math.log((x['p_win'] if y==0 else x['p_loss'])/(1-u))
        by[x['model']][key]=(base,side,int(y!=1),x['line'])
    out={}
    for name,rows in by.items():
        def calculate(keys):
            data=np.array([rows[k] for k in keys])
            status,side,decided,_=data.sum(0)
            return dict(n=len(keys),decided=int(decided),status_per_game=status/len(keys),
                        side_per_game=side/len(keys),side_per_decision=side/decided,
                        combined=(status+side)/len(keys))
        out[name]=dict(all=calculate(sorted(rows)),
                       by_line={str(l):calculate(sorted(k for k,r in rows.items() if r[3]==l))
                                for l in sorted(set(r[3] for r in rows.values()))})
    return out


def main():
    obs,ext,finals,point,gs,chronology,vintages,pending=verify_inputs()
    metrics=evaluate(obs)
    changes,ratings=strength(chronology,finals)
    outer=zipfile.ZipFile(io.BytesIO(pinned('NHL_V15_EXECUTED_UPGRADE_2026_10_24.zip',
        '8329a9efeb0eb5eeb705e416f3e688a56d9ac6236d01b877c48b355acede1fb2')))
    assert len({(x['game'],x['model'],x['market']) for x in obs if x['date']==D})==56
    new=[x for x in obs if x['date']==D]
    split=totals_components(obs)
    for model,table in split.items():
        assert abs(table['all']['combined']-metrics['OU '+model]['full']['mean'][1])<1e-12
    out=dict(totals_log_components=split,added_observations=new,ungraded_probabilities=pending,metrics=metrics,vintages=vintages,pending_game_sensitivity=bounds(pending,metrics),
             observations=len(obs),paired_games=len(finals),slates=gs,
             external=publishers(obs,ext,finals,point),strength=ratings,
             v15=v15_sensitivity(changes,point,finals),dependence=dependence(outer),
             solver=solver_audit(outer),pins=PINS,
             metric_order=['summed three-state Brier','natural log loss'],
             status='retrospective only, no promotion or sizing')
    print(json.dumps(out,sort_keys=True,indent=2,allow_nan=False,default=lambda x:x.tolist()))


if __name__=='__main__':
    main()
