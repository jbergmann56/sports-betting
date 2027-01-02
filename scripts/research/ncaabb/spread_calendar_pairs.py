"""January 1 M10a. Paired moving-block bootstrap of archived weekly losses."""
from hashlib import sha256
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3] / 'docs/research/implementations'
PINS = {
    '2026-12-31-ncaabb-22-weeks': 'daed8583ee217f5e8d671f13c8396270135130c32e2f1c57843821d8e36214d1',
    '2026-12-31-ncaabb-23-weeks': 'ebdc47605caca3ed7891fcbdf279062205f728ef7f3e7809b025c2b06c50a5df',
    '2027-01-01-ncaabb-02-effects': '5f0f574fa50e11c1758b0b6db67f4b125597118a484e4ace9a15c553365a0dba',
}
SCORES = ('brier', 'log')


def inputs():
    tables = []
    for name, pin in PINS.items():
        path = ROOT / (name + '.csv')
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(name)
        tables.append(pd.read_csv(path, float_precision='round_trip'))
    a, b, old = tables
    cols = ['week', 'n_t', 'n_a', 'mass', 'year']
    pd.testing.assert_frame_equal(a[cols], b[cols], check_exact=True)
    frame = a[cols].copy()
    for name, data in zip(SCORES, (a, b)):
        frame[name] = data.total_t - data.total_a
    return frame, old[old.term == 'total']


def expand(starts):
    """Ten circular pairs followed by an independently chosen singleton."""
    index = np.empty((len(starts), 21), dtype=np.int64)
    index[:, ::2] = starts
    index[:, 1::2] = (starts[:, :-1] + 1) % 21
    return index


def resample(mass, delta, index):
    den = mass[index].sum(axis=1)
    values = np.full((len(index), delta.shape[1]), np.nan)
    for i, col in enumerate(delta.T):
        num = (mass * col)[index].sum(axis=1)
        np.divide(num, den, out=values[:, i], where=den > 0)
    return values


def upper(count, n):
    z = NormalDist().inv_cdf(.99)
    p = count/n
    return (p + z*z/(2*n) + z*np.sqrt((p*(1-p)+z*z/(4*n))/n))/(1+z*z/n)


def summarize(draws, point, year, base=None):
    rows = []
    for score, est, x in zip(SCORES, point, draws.T):
        missing = int(np.isnan(x).sum())
        valid = x[~np.isnan(x)]
        if not len(valid) or not np.isfinite(valid).all():
            raise ValueError("invalid support")
        tail = .0125 if base else .025
        low, high = np.quantile(valid, [tail, 1-tail])
        row = dict(year=year, base=base or 'season', score=score, estimate=est,
                   coverage=1-2*tail, low=low, high=high, draws=len(x), missing=missing)
        if base:
            k = int((valid <= 0).sum())
            u = upper(k+missing, len(x))
            row.update(nonpositive=k, conditional=k/len(valid), adverse=(k+missing)/len(x),
                       upper99=u, passes=bool(low > 0 and u < .0125))
        rows.append(row)
    return rows


def analyze():
    frame, old = inputs()
    rng = np.random.Generator(np.random.PCG64(20270101))
    draws, point, rows = {}, {}, []
    for year, w in frame.groupby('year', sort=True):
        dates = pd.to_datetime(w.week)
        if len(w) != 21 or dates.dt.weekday.any() or not dates.diff().iloc[1:].dt.days.eq(7).all():
            raise ValueError("calendar")
        mass = w.mass.to_numpy()
        if mass[0] or mass[-1] or (mass < 0).any():
            raise ValueError("boundary or negative mass")
        delta = w[list(SCORES)].to_numpy()
        point[year] = np.average(delta, axis=0, weights=mass)
        draws[year] = np.vstack([
            resample(mass, delta, expand(rng.integers(21, size=(25000, 11))))
            for _ in range(20)])
        rows.extend(summarize(draws[year], point[year], year))
    for base in (2024, 2023):
        shift = point[2025] - point[base]
        orig = old[old.base == base].set_index('score').loc[list(SCORES)]
        np.testing.assert_allclose([point[2025], point[base], shift],
                                   orig[['later', 'earlier', 'shift']].to_numpy().T,
                                   atol=1e-12, rtol=0)
        rows.extend(summarize(draws[2025]-draws[base], shift, 2025, base))
    return pd.DataFrame(rows)
