"""M10d. Circular three-week resampling and an independent tail count."""
from itertools import combinations_with_replacement
from math import factorial

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_pairs as pairs


def expand(starts):
    if (starts.ndim != 2 or starts.shape[1] != 7 or starts.dtype.kind not in 'iu'
            or (starts < 0).any() or (starts >= 21).any()):
        raise ValueError('seven calendar positions required')
    return ((starts[:, :, None] + np.arange(3)) % 21).reshape(len(starts), 21)


def distribution(mass, delta, k=7):
    """Compress all empty triples into one type. Restore ordered multiplicity."""
    if len(mass) != 21 or not 1 <= k <= 7 or (mass < 0).any() or not mass.sum():
        raise ValueError('invalid calendar or block count')
    data = np.column_stack((mass, mass[:, None]*delta))
    triples = data + np.roll(data, -1, axis=0) + np.roll(data, -2, axis=0)
    active = triples[triples[:, 0] > 0]
    empty = 21-len(active)
    # Index zero is the empty triple, with empty possible starting positions.
    block = np.vstack((np.zeros(data.shape[1]), active))
    ix = np.array(list(combinations_with_replacement(range(len(block)), k)))
    fact = np.array([factorial(i) for i in range(k+1)])
    divisor = np.ones(len(ix), dtype=np.int64)
    for i in range(len(block)):
        divisor *= fact[(ix == i).sum(axis=1)]
    count = (fact[k]//divisor)*empty**(ix == 0).sum(axis=1)
    total = block[ix].sum(axis=1)
    keep = (total[:, 0] > 0) & (count > 0)
    if count[keep].sum()+empty**k != 21**k:
        raise ArithmeticError('multiplicity mismatch')
    return total[keep, 1:]/total[keep, :1], count[keep], empty**k


def tails(later, earlier, j):
    """Count unsupported draws adversely. Bracket floating ties at ±1e-12."""
    a, wa, ea = later
    b, wb, eb = earlier
    na, nb = int(wa.sum())+ea, int(wb.sum())+eb
    total = na*nb
    if total > np.iinfo(np.int64).max:
        raise OverflowError('pair count')
    missing = total-(na-ea)*(nb-eb)
    order = np.argsort(a[:, j])
    values = a[order, j]
    cum = np.r_[0, wa[order].cumsum()]

    def rate(offset):
        pos = np.searchsorted(values, b[:, j]+offset, side='right')
        return (missing+int(cum[pos] @ wb))/total

    return dict(empty_rate=missing/total, adverse_low=rate(-1e-12), adverse_high=rate(1e-12))


def analyze():
    frame, old = pairs.inputs()
    rng = np.random.Generator(np.random.PCG64(20270101))
    point, draws, dist, rows = {}, {}, {}, []
    for y, w in frame.groupby('year', sort=True):
        dates = pd.to_datetime(w.week)
        mass = w.mass.to_numpy()
        delta = w[list(pairs.SCORES)].to_numpy()
        if (len(w) != 21 or dates.dt.weekday.any() or mass[0] or mass[-1]
                or not dates.diff().iloc[1:].dt.days.eq(7).all()):
            raise ValueError('calendar drift')
        np.testing.assert_allclose(mass, w.n_t*w.n_a/(w.n_t+w.n_a).clip(lower=1),
                                   rtol=0, atol=1e-12)
        point[y] = np.average(delta, axis=0, weights=mass)
        dist[y] = distribution(mass, delta)
        draws[y] = np.vstack([pairs.resample(mass, delta, expand(rng.integers(21, size=(25000, 7))))
                              for _ in range(20)])
        for row in pairs.summarize(draws[y], point[y], y):
            rows.append(dict(row, empty_rate=dist[y][2]/21**7))
    for base in (2024, 2023):
        shift = point[2025]-point[base]
        ref = old[old.base == base].set_index('score').loc[list(pairs.SCORES)]
        np.testing.assert_allclose([point[2025], point[base], shift],
                                   ref[['later', 'earlier', 'shift']].to_numpy().T,
                                   atol=1e-12, rtol=0)
        summary = pairs.summarize(draws[2025]-draws[base], shift, 2025, base)
        for j, row in enumerate(summary):
            rows.append(dict(row, **tails(dist[2025], dist[base], j)))
    return pd.DataFrame(rows)
