"""Retrospective individual NHL home-win diagnostic. No pricing or live model use.
Input rows are (official integer ID, ISO league date, away, home, away goals, home goals).
Use only final NHL regular-season rows, reconciled across the two club schedules.
"""
from collections import Counter
from datetime import date
import hashlib
import json

import numpy as np
from scipy.special import expit


def evaluate(rows):
    """Return descriptive forward-season diagnostics without refitting any frozen release."""
    rows = sorted(rows)
    digest = hashlib.sha256(json.dumps(rows, separators=(',', ':')).encode()).hexdigest()
    if digest != '8e321722bca77bbdc0ca76c011843391b50f4be508de051e0ed834b023eb507b':
        raise ValueError('Input differs from the December 28 NHL schedule freeze.')
    assert len(set(g[0] for g in rows)) == len(rows) == 6560
    ledger, fits, anchors = [], [], {}
    spec = ['prior', 'current', 'prior5', 'prior5_decay42', 'prior5_cal180', 'zero5']
    def league(t):
        return "UTA" if t == "ARI" else t

    teams = sorted({league(t) for row in rows for t in row[2:4]})
    assert len(teams) == 32
    eye = np.eye(32)
    denominator = {}
    for year in range(2021, 2026):
        season = [r for r in rows if r[0] // 10000 == year * 100 + 2]
        assert len(season) == 1312 and len({r[0] for r in season}) == 1312
        assert set(Counter(league(t) for g in season for t in g[2:4]).values()) == {82}
        days = np.array([date.fromisoformat(r[1]).toordinal() for r in season])
        design = np.array([eye[teams.index(league(r[3]))] - eye[teams.index(league(r[2]))] for r in season])
        margins = np.array([r[5] - r[4] for r in season])
        assert np.all(margins != 0) and np.all((design ** 2).sum(1) == 2)
        if year > 2021:
            start = days.min() + 49
            denominator[year] = [int(days.min()), int(days.max()), int((days >= start).sum())]
            for day in sorted(set(days[days >= start])):
                before = days < day
                x, m = design[before], margins[before]
                assert np.linalg.matrix_rank(x) == 31
                current = np.linalg.lstsq(x, m, rcond=None)[0]
                def regularized(w):
                    xt = x.T * w
                    return np.linalg.solve(xt @ x + 5 * eye, xt @ m + 5 * prior)
                zero = np.linalg.solve(x.T @ x + 5 * eye, x.T @ m)
                base = regularized(np.ones(len(m)))
                recent = regularized(2. ** (-(day - days[before]) / 42.))
                for i in np.flatnonzero(days == day):
                    diffs = design[i] @ np.stack([prior, current, base, recent, base, zero], axis=1)
                    ledger.append([year, int(day), season[i][0], int(margins[i] > 0), *diffs])
        prior = np.linalg.lstsq(design, margins, rcond=None)[0]
        anchors[year] = dict(zip(teams, prior))
    arr = np.array(ledger)
    pred, weeks, outcomes, games = [], [], [], []
    for year in range(2023, 2026):
        train, test = arr[arr[:, 0] < year], arr[arr[:, 0] == year]
        assert train[:, 1].max() < test[:, 1].min()
        forecasts, params = [], []
        for j, label in enumerate(spec):
            x = np.column_stack((np.ones(len(train)), train[:, 4+j]))
            y = train[:, 3]
            w = np.ones(len(train))
            if label == 'prior5_cal180':
                w = 2. ** (-(denominator[year][0] - train[:, 1]) / 180.)
            beta = np.zeros(2)
            for _ in range(40):
                p = expit(x @ beta)
                step = np.linalg.solve((x.T * (w * p * (1-p))) @ x, x.T @ (w * (y-p)))
                beta += step
                if np.max(np.abs(step)) < 1e-12:
                    break
            assert np.max(np.abs(x.T @ (w * (y-expit(x @ beta))))) < 1e-7
            params.append(beta.tolist())
            forecasts.append(expit(beta[0] + beta[1] * test[:, 4+j]))
        pred.extend(np.array(forecasts).T)
        outcomes.extend(test[:, 3])
        games.extend(test[:, 2].astype(int).tolist())
        weeks.extend([(year, (int(d)-denominator[year][0])//7) for d in test[:, 1]])
        fits.append(dict(start_year=year, n_train=len(train), n_test=len(test), beta=params))
    p = np.asarray(pred)
    y = np.array(outcomes)[:, None]
    assert (p > 0).all() and (p < 1).all()
    b = (p-y)**2
    ll = -np.log(np.where(y, p, 1-p))
    rng = np.random.default_rng(20261228)
    boot = np.zeros((10000, len(spec)+1))
    summaries = {}
    for year in [2023, 2024, 2025, 0]:
        idx = np.array([a == year or year == 0 for a, w in weeks])
        blocks = sorted(set(weeks[i] for i in np.flatnonzero(idx)))
        summaries[year] = dict(n=int(idx.sum()), weeks=len(blocks), home_rate=float(y[idx].mean()),
                               calibration=(p[idx]-y[idx]).mean(0).tolist(),
                               brier=b[idx].mean(0).tolist(), log_loss=ll[idx].mean(0).tolist())
        if year:
            sums = np.array([[*b[mask].sum(0), sum(mask)] for block in blocks
                             for mask in [[w == block for w in weeks]]])
            boot += sums[rng.integers(len(sums), size=(len(boot),len(sums)))].sum(1)
    boot = boot[:, :-1] / boot[:, -1:]
    delta = np.quantile(boot-boot[:, [2]], [.025,.975], axis=0)
    encoded = json.dumps(sorted([gid,int(v[0]),*[round(float(a),10) for a in pr]]
                                for gid,v,pr in zip(games,y,p)),separators=(',',':')).encode()
    differences = b - b[:, [2]]
    paired = boot - boot[:, [2]]
    deviations = paired - differences.mean(0)
    selected = [0, 1, 3, 4, 5]
    scale = deviations[:, selected].std(axis=0, ddof=1)
    width = np.quantile(np.max(abs(deviations[:, selected] / scale), axis=1), .95) * scale
    centers = differences[:, selected].mean(0)
    simultaneous = dict(zip([spec[i] for i in selected], np.stack([centers-width, centers+width],axis=1).tolist()))
    return dict(order=spec, simultaneous=simultaneous, counts=denominator, fits=fits, results=summaries,
                delta_interval=delta.tolist(), ledger_sha256=hashlib.sha256(encoded).hexdigest()), anchors
