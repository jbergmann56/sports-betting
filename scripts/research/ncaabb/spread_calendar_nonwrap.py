"""M10c. Compare nonwrapping simulations with the enumerated calendar law."""
from hashlib import sha256

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_boundary as boundary

opening = boundary.opening
PIN = 'd81ec73b5a219559c144343fe43057323caa03c891063e0f676d7e3fedb76f2e'
WIDTH = 5e-8


def indices(starts):
    """Ten starts in [0,19], then a singleton in [0,20]."""
    if (starts.ndim != 2 or starts.shape[1] != 11 or not np.issubdtype(starts.dtype, np.integer)
            or (starts < 0).any() or (starts[:, :10] >= 20).any() or (starts[:, 10] >= 21).any()):
        raise ValueError('invalid nonwrapping draw')
    out = np.empty((len(starts), 21), dtype=int)
    out[:, ::2] = starts
    out[:, 1::2] = starts[:, :10]+1
    return out


def quantile(hist, q, base=None):
    """Left quantile on a centered bin grid, conditional on positive mass.

    Compare integer cumulative counts against the rational q/10000. The
    difference distribution uses the CDF of the later year at base+offset.
    """
    if not 0 < q < 10000 or hist.sum() == 0:
        raise ValueError('invalid quantile or empty histogram')
    cdf = hist.cumsum()
    if base is None:
        rank = (q*int(cdf[-1])+9999)//10000
        return int(np.searchsorted(cdf, rank))-len(hist)//2
    if base.shape != hist.shape or base.sum() == 0:
        raise ValueError('incompatible histogram')
    pos = np.flatnonzero(base)
    weights = base[pos].tolist()
    target = q * int(cdf[-1]) * int(base.sum())
    lo, hi = -len(hist), len(hist)-1
    while hi-lo > 1:
        mid = (lo+hi)//2
        ix = pos+mid
        vals = np.where(ix < 0, 0, cdf[ix.clip(0, len(hist)-1)])
        count = sum(x*y for x, y in zip(vals.tolist(), weights))
        if 10000*count >= target:
            hi = mid
        else:
            lo = mid
    return hi


def analyze():
    path = opening.ROOT/'2027-01-01-ncaabb-23-boundary.csv'
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError('M10c count drift')
    ref = pd.read_csv(path, float_precision='round_trip').set_index(['base', 'score'])
    frame, _ = opening.inputs()
    rng = np.random.Generator(np.random.PCG64(20270101))
    draws, point, hist, rows = {}, {}, {}, []
    for year, w in frame.groupby('year', sort=True):
        mass = w.mass.to_numpy()
        scores = w[list(opening.SCORES)].to_numpy()
        if len(mass) != 21 or mass[0] or mass[-1]:
            raise ValueError('unexpected endpoints')
        point[year] = np.average(scores, axis=0, weights=mass)
        draws[year] = np.vstack([
            opening.resample(mass, scores, indices(rng.integers([20]*10+[21], size=(25000, 11))))
            for _ in range(20)])
        hist[year], empty, total = boundary.distribution(mass, scores, WIDTH)
        for j, row in enumerate(opening.summarize(draws[year], point[year], year)):
            row.update(grid_low=WIDTH*quantile(hist[year][j], 250),
                       grid_high=WIDTH*quantile(hist[year][j], 9750),
                       empty_rate=empty/total)
            rows.append(row)
    for base in (2024, 2023):
        shifts = draws[2025]-draws[base]
        summary = opening.summarize(shifts, point[2025]-point[base], 2025, base)
        for j, row in enumerate(summary):
            a, b = hist[2025][j], hist[base][j]
            r = ref.loc[base, row['score']]
            np.testing.assert_allclose(row['estimate'], r['shift'], atol=1e-12, rtol=0)
            row.update(grid_low=WIDTH*quantile(a, 125, b),
                       grid_high=WIDTH*quantile(a, 9875, b),
                       empty_rate=r.unsupported, adverse_low=r.adverse_low,
                       adverse_high=r.worst_high)
            rows.append(row)
    return pd.DataFrame(rows)
