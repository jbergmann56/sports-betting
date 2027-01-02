"""M10c. Nonwrapping adjacent pair counts with all singleton positions retained."""
from hashlib import sha256
from itertools import combinations, islice
from math import factorial

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_pair_counts as counts

opening = counts.opening
PIN = "793c44d3b4252e97644101eb2de2fbd3e253612b4f7419cf80be4e2304f89ad2"


def distribution(mass, scores, width=5e-8):
    """Enumerate pair-start multiplicities by stars and bars, then add a singleton."""
    n = len(mass)
    k = n//2
    if (n < 3 or n % 2 == 0 or k > 10 or mass.shape != (n,) or scores.ndim != 2
            or len(scores) != n or not np.isfinite(mass).all() or (mass < 0).any()
            or not (mass > 0).any() or not np.isfinite(scores).all()
            or np.max(abs(scores)) >= .05 or not 5e-8 <= width <= .01):
        raise ValueError("invalid calendar, mass, scores or width")
    radius = int(np.ceil(.05/width)) + 1
    hist = np.zeros((scores.shape[1], 2*radius+1), dtype=np.int64)
    weeks = np.column_stack((mass, scores*mass[:, None]))
    pairs = weeks[:-1]+weeks[1:]
    active = pairs[pairs[:, 0] > 0]
    empty = len(pairs)-len(active)
    # The last category covers empty pairs. Zero multiplicity removes it if absent.
    bars = combinations(range(k+len(active)), len(active))
    facts = np.array([factorial(i) for i in range(k+1)], dtype=np.int64)
    while batch := list(islice(bars, 20000)):
        mult = np.diff(np.array(batch), axis=1, prepend=-1, append=k+len(active))-1
        ways = facts[k] // facts[mult].prod(axis=1) * empty**mult[:, -1]
        sums = mult[:, :-1] @ active
        for week in weeks:
            draw = sums+week
            ok = draw[:, 0] > 0
            for j, bins in enumerate(hist, 1):
                pos = np.floor(draw[ok, j]/draw[ok, 0]/width).astype(int)+radius
                np.add.at(bins, pos, ways[ok])
    total = (n-1)**k*n
    missing = empty**k*int((mass == 0).sum())
    if not np.all(hist.sum(axis=1) == total-missing):
        raise ArithmeticError("incomplete support")
    return hist, missing, total


def analyze(width=5e-8):
    path = opening.ROOT/'2027-01-01-ncaabb-23-counts.csv'
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("M10b drift")
    old = pd.read_csv(path, float_precision='round_trip').set_index(['base', 'score'])
    data, _ = opening.inputs()
    dist, point = {}, {}
    for year, w in data.groupby('year'):
        dates = pd.to_datetime(w.week)
        if len(w) != 21 or dates.dt.weekday.any() or not dates.diff().iloc[1:].dt.days.eq(7).all():
            raise ValueError("calendar drift")
        m = (w.n_t*w.n_a/(w.n_t+w.n_a).clip(lower=1)).to_numpy()
        np.testing.assert_allclose(m, w.mass, atol=1e-12, rtol=0)
        if m[0] or m[-1]:
            raise ValueError("nonempty boundary")
        scores = w[list(opening.SCORES)].to_numpy()
        point[year] = np.average(scores, weights=m, axis=0)
        dist[year] = distribution(m, scores, width)
    rows = []
    a, ma, ta = dist[2025]
    for base in (2024, 2023):
        b, mb, tb = dist[base]
        for i, score in enumerate(opening.SCORES):
            ref = old.loc[base, score]
            shift = point[2025][i]-point[base][i]
            np.testing.assert_allclose(shift, ref['shift'], atol=1e-12, rtol=0)
            tail = counts.bounds(a[i], b[i], ta*tb)
            rows.append(dict(base=base, score=score, shift=shift, width=width,
                             ordered_each=ta, empty_later=ma, empty_earlier=mb,
                             circular_low=ref.adverse_low, circular_high=ref.worst_high,
                             circular_empty=ref.unsupported, **tail,
                             delta_low=tail['adverse_low']-ref.worst_high,
                             delta_high=tail['worst_high']-ref.adverse_low))
    return pd.DataFrame(rows)
