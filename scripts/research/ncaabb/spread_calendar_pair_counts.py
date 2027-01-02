"""M10b. Count ordered two-week bootstrap samples without Monte Carlo."""
from hashlib import sha256
from itertools import combinations_with_replacement, islice
from math import comb, factorial

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_pairs as opening


def distribution(mass, scores, width=5e-8):
    """Return integer score histograms, empty count, total count and supported states."""
    n = len(mass)
    k = n//2
    total = n**(k+1)
    if (n < 3 or n % 2 == 0 or total > np.iinfo(np.int64).max or k > 10
            or mass.shape != (n,) or scores.ndim != 2 or len(scores) != n
            or not np.isfinite(mass).all() or not np.isfinite(scores).all()
            or np.any(mass < 0) or not np.any(mass > 0)
            or not 5e-8 <= width <= .01 or np.max(abs(scores)) >= .05):
        raise ValueError('invalid calendar, scores or bin width')
    radius = int(np.ceil(.05/width)) + 1
    hist = np.zeros((scores.shape[1], 2*radius+1), dtype=np.int64)
    single = np.column_stack([mass, mass[:, None]*scores])
    pairs = single + np.roll(single, -1, axis=0)
    # Pool empty starts only. Active positions stay distinct even at equal scores.
    e = int(sum(pairs[:, 0] == 0))
    s = int(sum(mass == 0))
    choices = np.vstack([pairs[pairs[:, 0] > 0], np.zeros(single.shape[1])]) if e else pairs
    extras = [(v, 1) for v in single if v[0] > 0]
    if s:
        extras.append((np.zeros(single.shape[1]), s))
    fact = np.array([factorial(i) for i in range(k+1)], dtype=np.int64)
    seq = combinations_with_replacement(range(len(choices)), k)
    states = 0
    while batch := list(islice(seq, 25000)):
        ix = np.array(batch)
        counts = np.column_stack([(ix == j).sum(axis=1) for j in range(len(choices))])
        weight = fact[k] // fact[counts].prod(axis=1)
        if e:
            weight *= e**counts[:, -1]
        sums = counts @ choices
        for extra, multiplier in extras:
            valid = sums[:, 0] + extra[0] > 0
            v = sums[valid] + extra
            states += len(v)
            multiplicity = weight[valid]*multiplier
            for j, bins in enumerate(hist, 1):
                index = np.floor(v[:, j]/v[:, 0]/width).astype(np.int64) + radius
                np.add.at(bins, index, multiplicity)
    missing = e**k * s
    expected = comb(k+len(choices)-1, k)*len(extras) - int(missing > 0)
    if states != expected or not (hist.sum(axis=1) == total-missing).all():
        raise ArithmeticError('incomplete enumeration')
    return hist, missing, total, states


def bounds(later, earlier, total):
    """Bound later <= earlier. Include same and neighboring bins only in upper count."""
    if later.shape != earlier.shape:
        raise ValueError('different grids')
    supported = int(later.sum())*int(earlier.sum())
    if not 0 < supported <= total:
        raise ValueError('invalid support')
    cdf = np.cumsum(later)
    i = np.flatnonzero(earlier)
    # Each seasonal count fits int64. Products across years require Python integers.
    def cumulative(offset):
        end = i+offset
        values = np.where(end < 0, 0, cdf[np.clip(end, 0, len(cdf)-1)])
        return sum(a*b for a, b in zip(values.tolist(), earlier[i].tolist()))
    low, high = cumulative(-2), cumulative(1)
    missing = total-supported
    return dict(conditional_low=low/supported, conditional_high=high/supported,
                unsupported=missing/total, worst_low=low/total,
                adverse_low=(low+missing)/total, worst_high=(high+missing)/total)


def analyze(width=5e-8):
    frame, _ = opening.inputs()
    path = opening.ROOT/'2027-01-01-ncaabb-22-pairs.csv'
    if sha256(path.read_bytes()).hexdigest() != 'c5067087a479ec6d00d729eabc67243990224df6604fb248ffc4ad62fc85f776':
        raise ValueError('M10a drift')
    old = pd.read_csv(path, dtype={'base': str}, float_precision='round_trip')
    dist = {}
    for year, w in frame.groupby('year'):
        dates = pd.to_datetime(w.week)
        if len(w) != 21 or dates.dt.weekday.any() or not dates.diff().iloc[1:].dt.days.eq(7).all():
            raise ValueError('calendar drift')
        m = (w.n_t*w.n_a/(w.n_t+w.n_a).clip(lower=1)).to_numpy()
        np.testing.assert_allclose(m, w.mass, atol=1e-12, rtol=0)
        dist[year] = distribution(m, w[list(opening.SCORES)].to_numpy(), width)
    a, ma, ta, na = dist[2025]
    rows = []
    for base in (2024, 2023):
        b, mb, tb, nb = dist[base]
        for j, score in enumerate(opening.SCORES):
            r, = old[(old.base == str(base)) & (old.score == score)].itertuples()
            tail = bounds(a[j], b[j], ta*tb)
            np.testing.assert_allclose(tail['unsupported'], (ma*tb+mb*ta-ma*mb)/(ta*tb),
                                       rtol=0, atol=1e-15)
            rows.append(dict(base=base, score=score, shift=r.estimate, bin_width=width,
                             later_states=na, earlier_states=nb, ordered_each=ta,
                             empty_later=ma, empty_earlier=mb, simulated_adverse=r.adverse,
                             **tail))
    return pd.DataFrame(rows)
