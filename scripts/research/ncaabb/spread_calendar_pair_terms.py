"""M10e. Reuse the opening calendar draws for signed loss components."""
from hashlib import sha256

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_pairs as pairs

OPENING = 'c5067087a479ec6d00d729eabc67243990224df6604fb248ffc4ad62fc85f776'
TERMS = ('linear', 'remaining', 'difference', 'total')


def read(name, pin):
    path = pairs.ROOT/(name+'.csv')
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    return pd.read_csv(path, float_precision='round_trip')


def components(w, other):
    """Columns are L, R and total, all reductions minus increases."""
    cols = [w[key+'_t']-w[key+'_a'] for key in ('linear', other, 'total')]
    return np.column_stack(cols)


def decompose(x):
    linear, remaining, total = np.moveaxis(x, -2, 0)
    np.testing.assert_allclose(linear+remaining, total, atol=1e-12, rtol=0)
    return np.stack((linear, remaining, linear-remaining, total), axis=-2)


def analyze():
    b, l, old = [read(name, pin) for name, pin in pairs.PINS.items()]
    opening = read('2027-01-01-ncaabb-22-pairs', OPENING)
    keys = ['year', 'week', 'n_t', 'n_a', 'mass']
    pd.testing.assert_frame_equal(b[keys], l[keys], check_exact=True)
    rng = np.random.Generator(np.random.PCG64(20270101))
    point, draws, rows = {}, {}, []
    for year, w in b.groupby('year', sort=True):
        dates = pd.to_datetime(w.week)
        if len(w) != 21 or dates.dt.weekday.any() or not dates.diff().iloc[1:].dt.days.eq(7).all():
            raise ValueError('calendar')
        m = w.mass.to_numpy()
        np.testing.assert_allclose(m, w.n_t*w.n_a/(w.n_t+w.n_a).clip(lower=1),
                                   atol=1e-12, rtol=0)
        x = np.stack((components(w, 'squared'), components(l.loc[w.index], 'remainder')), axis=-1)
        if not np.isfinite(x).all():
            raise ValueError('invalid terms')
        decompose(x)
        # Match the opening column-wise summation order down to the last bit.
        point[year] = decompose(np.average(np.asfortranarray(x), axis=0, weights=m))
        raw = np.vstack([pairs.resample(m, x.reshape(21, 6),
                                        pairs.expand(rng.integers(21, size=(25000, 11))))
                         for _ in range(20)])
        draws[year] = decompose(raw.reshape(-1, 3, 2))
        for j, term in enumerate(TERMS):
            for row in pairs.summarize(draws[year][:, j], point[year][j], year):
                rows.append(dict(term=term, **row))
    for base in (2024, 2023):
        shift = point[2025]-point[base]
        diff = draws[2025]-draws[base]
        for j, term in enumerate(TERMS):
            for i, row in enumerate(pairs.summarize(diff[:, j], shift[j], 2025, base)):
                name = ('squared', 'remainder')[i]
                key = {'remaining': name, 'difference': 'linear_minus_'+name}.get(term, term)
                ref = old[(old.base == base) & (old.score == row['score']) & (old.term == key)]
                np.testing.assert_allclose(ref[['later', 'earlier', 'shift']].to_numpy(),
                                           [[point[2025][j, i], point[base][j, i], shift[j, i]]],
                                           atol=1e-12, rtol=0)
                rows.append(dict(term=term, **row))
    result = pd.DataFrame(rows)
    totals = result[result.term == 'total'].drop(columns='term').reset_index(drop=True)
    if totals.to_csv(index=False) != opening.to_csv(index=False):
        raise ValueError("opening totals changed")
    return result
