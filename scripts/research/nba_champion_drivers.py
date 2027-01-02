"""Read-only research on the two paired historical cohorts. No training or policy."""
from collections import defaultdict
import datetime
from itertools import groupby
from math import comb
import numpy as np
import nba_same_day_paired_audit as frozen

GROUPS = ('history', 'b2b', 'three4', 'four6', 'rest', 'cum_margin', 'ewma_margin')


def capture(release, games):
    init, _, update = frozen.blocks(release[0])
    env = frozen.state(init, release[1])
    out = {}
    last = None
    for day, rows in groupby(games, key=lambda g: g['date']):
        rows = list(rows)
        season = rows[0]['season']
        if season > frozen.SEASONS[-1]:
            break
        date = frozen.DATE(day)
        if season in frozen.SEASONS and 0 < (date-last).days <= 7:
            frozen.check(env['season'] == season)
            for g in rows:
                a, h = g['away'], g['home']
                counts = [env['teams'][t]['games'] for t in (a,h)]
                stage = 'early' if max(counts)<20 else 'established' if min(counts)>=20 else 'mixed'
                out[g['game_key']] = (env['makefeature'](h,a,date), stage, g)
        env['bydate'] = {day:rows}
        exec(update,env)
        last = date
    return out


def losses(grid, keys, config):
    # 128 crossed feature sets, bit 0 chooses history. Other bits choose the
    # feature implementation for a single named term within that same history.
    masks = np.arange(2**len(GROUPS))
    result = []
    for name in ('spread_structural','moneyline_structural'):
        model = config['models'][name]
        values = np.full((len(keys),len(masks)),float(model['intercept']))
        for f in model['features']:
            col = f['Feature']
            x = np.array([[grid[h,i][k][0][col] for k in keys] for h in (0,1) for i in (0,1)])
            term = col.removesuffix('_diff_home')
            if term in GROUPS[1:]:
                flag = (masks >> GROUPS.index(term)) & 1
            else:
                frozen.check(np.array_equal(x[0],x[1]) and np.array_equal(x[2],x[3]))
                flag = 0
            features = x[2*(masks & 1)+flag].T
            values += f['Coefficient_Standardized']*(features-f['Scaler_Mean'])/f['Scaler_Scale']
        result.append(values)
    return result[0], 1/(1+np.exp(-result[1]))


def shapley(loss):
    n = len(GROUPS)
    contributions = []
    for i in range(n):
        step = 1 << i
        contributions.append(sum((loss[:,m+step]-loss[:,m])/(n*comb(n-1,m.bit_count()))
                                 for m in range(1 << n) if not m & step))
    x = np.array(contributions).T
    frozen.check(np.max(np.abs(x.sum(axis=1)-(loss[:,-1]-loss[:,0]))) < 1e-10)
    return x


def bounds(dates, values):
    agg = defaultdict(list)
    for day, v in zip(dates, values, strict=True):
        agg[day-datetime.timedelta(days=day.weekday())].append(v)
    sums = np.array([np.sum(v,axis=0) for v in agg.values()])
    sizes = np.array([len(v) for v in agg.values()])
    w = len(sizes)
    idx = np.random.default_rng(2911).integers(0,w,(3000,w))
    reps = sums[idx].sum(axis=1)/sizes[idx].sum(axis=1)[:,None]
    return np.vstack([values.mean(axis=0), np.quantile(reps,[.025,.975],axis=0)]).T.tolist()


def calibration(p,y,dates):
    groups = []
    for i in range(10):
        keep = np.floor(p*10)==i
        if keep.any():
            groups.append([i, int(keep.sum()), float(p[keep].mean()),float(y[keep].mean())])
    return dict(n=len(p), mean_p=float(p.mean()), observed=float(y.mean()),
                bias=bounds(dates,(p-y)[:,None])[0],
                ece=sum(n*abs(a-b) for _,n,a,b in groups)/len(y), bands=groups)


def analyze(paths, reference):
    history, _ = frozen.trace(*paths[:3])
    rel = [frozen.load_release(paths[5],frozen.R4,history),frozen.load_release(paths[4],frozen.R3,history)]
    grid = {(h,i):capture(rel[i],rel[h][2]) for h in (0,1) for i in (0,1)}
    left = grid[0,0]
    frozen.check(all(x.keys()==left.keys() for x in grid.values()))
    results = {}
    for season in frozen.SEASONS:
        keys = [k for k in left if left[k][2]['season']==season]
        baseline = reference[season]
        frozen.check(len(keys)==baseline['n'])
        for k in keys:
            for run in grid.values():
                frozen.check(run[k][1]==left[k][1])
                for field in ('date','away','home','away_score','home_score'):
                    frozen.check(run[k][2][field]==left[k][2][field])
        dates = [frozen.DATE(left[k][2]['date']) for k in keys]
        stage = np.array([left[k][1] for k in keys])
        truth = np.array([float(left[k][2]['home_score'])-float(left[k][2]['away_score']) for k in keys])
        y = (truth>0).astype(float)
        margin, p = losses(grid,keys,rel[0][1])
        mae = np.abs(margin-truth[:,None])
        brier = (p-y[:,None])**2
        logloss = -np.log(np.where(y[:,None],p,1-p))
        for metric,v in [('margin_mae',mae),('brier',brier),('log_loss',logloss)]:
            frozen.check(np.max(np.abs(v[:,[-1,0]].mean(axis=0)-baseline['estimates'][metric][:2]))<1e-10)
        groups = {}
        for label in ('early','mixed','established'):
            keep = stage==label
            d = [day for day,ok in zip(dates,keep) if ok]
            if d:
                groups[label] = dict(n=len(d), margin_R3_R4=mae[keep][:,[-1,0]].mean(axis=0).tolist(),
                    delta_mae_brier=bounds(d,np.column_stack([v[keep,-1]-v[keep,0] for v in (mae,brier)])))
        results[season] = dict(n=len(keys), margin=dict(zip(GROUPS,bounds(dates,shapley(mae)))),
            brier=dict(zip(GROUPS,bounds(dates,shapley(brier)))),
            mae_R4_historyOnly_featuresOnly_R3=mae[:,[0,1,-2,-1]].mean(axis=0).tolist(),
            stages=groups, R3=calibration(p[:,-1],y,dates), R4=calibration(p[:,0],y,dates))
    return results
