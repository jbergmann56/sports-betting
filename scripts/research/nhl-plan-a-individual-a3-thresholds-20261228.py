"""Individual-game season-forward sensitivity on fixed score events.
Same frozen six-column schedule input as the A3 ML test. No market quotes.
"""
from datetime import date
import hashlib
import json

import numpy as np
from scipy.special import expit


def _ratings(x, y, w, center, penalty):
    # Remove the league intercept for totals. Do not estimate a home term in SRS.
    if np.all(x.sum(1) == 2):
        x = x - np.average(x, axis=0, weights=w)
        y = y - np.average(y, weights=w)
    if not penalty:
        return np.linalg.lstsq(x, y, rcond=None)[0]
    xt = x.T * w
    return np.linalg.solve(xt @ x + penalty * np.eye(x.shape[1]), xt @ y + penalty * center)


def _features(rows):
    clubs = sorted({t for g in rows for t in g[2:4]} - {"ARI"})
    eye = np.eye(len(clubs))
    def club(t):
        return eye[clubs.index("UTA" if t == "ARI" else t)]
    prior = {}
    for yr in range(2021, 2026):
        season = [r for r in rows if r[0] // 10000 == yr * 100 + 2]
        days = np.array([date.fromisoformat(g[1]).toordinal() for g in season])
        diff = np.array([club(g[3]) - club(g[2]) for g in season])
        signed = np.array([g[5] - g[4] for g in season])
        total = np.array([g[5] + g[4] for g in season])
        designs = [(diff, signed), (abs(diff), total)]
        start = days.min()
        if yr > 2021:
            for day in sorted(set(days[days >= start+49])):
                ix, now = days < day, days == day
                w = np.ones(ix.sum())
                decay = 2. ** (-(day-days[ix])/42.)
                feats = []
                for j, (design, response) in enumerate(designs):
                    x, y, prev = design[ix], response[ix], prior[j]
                    assert np.linalg.matrix_rank(x - x.mean(0) if j else x) == 31
                    base = _ratings(x, y, w, prev, 5)
                    ratings = [prev, _ratings(x, y, w, 0, 0), base,
                               _ratings(x, y, decay, prev, 5), base,
                               _ratings(x, y, w, 0, 5)]
                    feats.append(design[now] @ np.array(ratings).T)
                for i, k in enumerate(np.flatnonzero(now)):
                    yield [yr, start, day, season[k][0], signed[k], total[k], feats[0][i], feats[1][i]]
        for j, (x, y) in enumerate(designs):
            prior[j] = _ratings(x, y, np.ones(len(y)), 0, 0)


def _predict(train, test, target, col):
    forecasts, coefficients = [], []
    t = np.array([r[2] for r in train])
    assert max(t) < test[0][1]
    for j in range(6):
        x = np.array([[1., r[col][j]] for r in train])
        w = 2. ** (-(test[0][1]-t)/180.) if j == 4 else np.ones(len(t))
        beta = np.zeros(2)
        for _ in range(40):
            p = expit(x @ beta)
            step = np.linalg.solve((x.T * (w*p*(1-p))) @ x, x.T @ (w*(target-p)))
            beta += step
            if max(abs(step)) < 1e-12:
                break
        assert max(abs(x.T @ (w*(target-expit(x @ beta))))) < 1e-7
        coefficients.append(beta.tolist())
        forecasts.append(expit(beta[0] + beta[1]*np.array([r[col][j] for r in test])))
    return np.array(forecasts).T, coefficients


def evaluate_thresholds(rows):
    """Evaluate home margin >1.5 and three linked total-goal targets."""
    rows = sorted(rows)
    digest = hashlib.sha256(json.dumps(rows, separators=(',', ':')).encode()).hexdigest()
    if digest != '8e321722bca77bbdc0ca76c011843391b50f4be508de051e0ed834b023eb507b':
        raise ValueError('Unexpected official schedule input')
    data = list(_features(rows))
    labels = ['home_by_2', 'push6', 'over6_decided', 'over6.5']
    spec = ['prior', 'current', 'prior5', 'prior5_decay42', 'prior5_cal180', 'zero5']
    records, fits, ids = [], {}, []
    for year in [2023, 2024, 2025]:
        train = [r for r in data if r[0] < year]
        test = [r for r in data if r[0] == year]
        ps, fits[year] = [], {}
        for j, event in enumerate([lambda r: r[4] >= 2, lambda r: r[5] == 6, lambda r: r[5] > 6]):
            sample = [r for r in train if j != 2 or r[5] != 6]
            p, params = _predict(sample, test, np.array(list(map(event, sample)), float), 6 if j == 0 else 7)
            fits[year][labels[j]] = dict(n=len(sample), beta=params)
            ps.append(p)
        over = (1-ps[1])*ps[2]
        under = (1-ps[1])*(1-ps[2])
        assert np.max(abs(over + under + ps[1] - 1)) < 1e-12
        for i, r in enumerate(test):
            ids.append(r[3])
            records.append((year, (int(r[2])-int(r[1]))//7,
                            [r[4] >= 2, r[5] == 6, r[5] > 6, r[5] > 6],
                            [ps[0][i], ps[1][i], ps[2][i], over[i]]))
    assert len(set(ids)) == len(ids) == 2937
    y = np.array([r[2] for r in records], float)[:, :, None]
    p = np.array([r[3] for r in records])
    assert (p > 0).all() and (p < 1).all()
    include = np.ones_like(y)
    include[:, 2] -= y[:, 1]
    brier = (p-y)**2
    diff = (brier-brier[:, :, 2:3])*include
    log = -np.log(np.where(y, p, 1-p))
    stats = {}
    rng = np.random.default_rng(20261228)
    samples = np.zeros((10000, 4, 7))
    for yr in [2023, 2024, 2025, 0]:
        mask = np.array([yr == 0 or yr == r[0] for r in records])
        stats[yr] = {}
        for j, name in enumerate(labels):
            ok = mask & (include[:, j, 0] > 0)
            stats[yr][name] = dict(n=int(ok.sum()), positives=int(y[ok,j].sum()),
                                   brier=brier[ok,j].mean(0).tolist(),
                                   log_loss=log[ok,j].mean(0).tolist(),
                                   calibration=(p[ok,j]-y[ok,j]).mean(0).tolist())
        if yr:
            weekly = []
            for w in sorted({r[1] for r in records if r[0] == yr}):
                ok = mask & np.array([r[1] == w for r in records])
                weekly.append(np.hstack((diff[ok].sum(0), include[ok].sum(0))))
            samples += np.array(weekly)[rng.integers(len(weekly), size=(len(samples),len(weekly)))].sum(1)
    assert np.all(samples[:, :, -1] > 0)
    selected = [0, 1, 3, 4, 5]
    boot = samples[:, :, selected]/samples[:, :, -1:]
    mean = diff.sum(0)[:, selected]/include.sum(0)
    scale = boot.std(0, ddof=1)
    width = np.quantile(abs((boot-mean)/scale).max(axis=(1, 2)), .95)*scale
    hash_rows = json.dumps(sorted([[k, pr.round(10).tolist()] for k, pr in zip(ids,p)]),
                           separators=(',', ':')).encode()
    return dict(input_sha256=digest, forecasts_sha256=hashlib.sha256(hash_rows).hexdigest(),
                order=spec, results=stats, fits=fits, contrasts=[spec[k] for k in selected],
                simultaneous=dict(zip(labels, np.stack([mean-width,mean+width], axis=2).tolist())))
