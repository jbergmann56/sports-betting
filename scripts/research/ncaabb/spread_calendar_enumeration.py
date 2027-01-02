"""Numerical bounds on the M9 total-shift bootstrap tail by count enumeration."""
from hashlib import sha256
from itertools import combinations
from math import comb, factorial
from pathlib import Path

import numpy as np
import pandas as pd

STEP = 1e-7
LIMIT = 500000


def halves(data, n):
    """Stars and bars for one half of the active positions, indexed by draw count."""
    k = len(data)
    fact = np.array([factorial(i) for i in range(n+1)], dtype=float)
    for i in range(n+1):
        bars = np.array(list(combinations(range(i+k-1), k-1)), dtype=int)
        counts = np.diff(bars, axis=1, prepend=-1, append=i+k-1)-1
        yield counts @ data, 1/fact[counts].prod(axis=1)


def distribution(mass, scores):
    """Each active week has probability 1/n. The last bucket pools all empty weeks."""
    n = len(mass)
    active = mass > 0
    k = int(active.sum())
    if (not 2 <= k <= n or scores.ndim != 2 or len(scores) != n
            or not np.isfinite(mass).all() or (mass < 0).any()
            or not np.isfinite(scores).all() or np.max(abs(scores)) >= LIMIT*STEP):
        raise ValueError("invalid weekly input")
    data = np.column_stack((mass, scores*mass[:, None]))[active]
    left = list(halves(data[:k//2], n))
    right = list(halves(data[k//2:], n))
    hist = np.zeros((scores.shape[1], 2*LIMIT+1))
    states = 0
    for i, (a, wa) in enumerate(left):
        for j, (b, wb) in enumerate(right[:n+1-i]):
            if i+j == 0:
                continue
            empty = n-i-j
            scale = factorial(n)*(n-k)**empty/(factorial(empty)*n**n)
            states += len(a)*len(b)
            step = max(1, 300000//len(b))
            for start in range(0, len(a), step):
                sl = slice(start, start+step)
                prob = scale * np.outer(wa[sl], wb)
                den = np.add.outer(a[sl, 0], b[:, 0])
                for col, bins in enumerate(hist, 1):
                    num = np.add.outer(a[sl, col], b[:, col])
                    index = np.floor(num / den / STEP).astype(int) + LIMIT
                    np.add.at(bins, index, prob)
    missing = ((n-k)/n)**n
    if states != comb(n+k, k)-1:
        raise ValueError("incomplete enumeration")
    np.testing.assert_allclose(hist.sum(axis=1), 1-missing, atol=1e-12, rtol=0)
    return hist, missing, states


def bounds(later, earlier, missing):
    """P(later <= earlier). Allow either ordering within one bin, plus roundoff."""
    if later.shape != earlier.shape or not 0 <= missing < 1:
        raise ValueError("incompatible distributions")
    cdf = np.cumsum(later)
    lo = earlier[2:] @ cdf[:-2]
    hi = earlier[:-1] @ cdf[1:] + earlier[-1]*cdf[-1]
    support = 1-missing
    np.testing.assert_allclose(cdf[-1]*earlier.sum(), support, atol=1e-11, rtol=0)
    lo, hi = max(0., lo-1e-10), min(support, hi+1e-10)
    return dict(conditional_low=lo/support, conditional_high=hi/support,
                missing=missing, worst_low=lo, worst_high=hi+missing)


def analyze(repo=Path(".")):
    root = repo/"docs/research/implementations"
    scores = ("brier", "log")
    pins = {
        "2026-12-31-ncaabb-22-weeks": "daed8583ee217f5e8d671f13c8396270135130c32e2f1c57843821d8e36214d1",
        "2026-12-31-ncaabb-23-weeks": "ebdc47605caca3ed7891fcbdf279062205f728ef7f3e7809b025c2b06c50a5df",
        "2027-01-01-ncaabb-02-effects": "5f0f574fa50e11c1758b0b6db67f4b125597118a484e4ace9a15c553365a0dba",
    }
    for key, digest in pins.items():
        if sha256((root/(key+".csv")).read_bytes()).hexdigest() != digest:
            raise ValueError("checkpoint drift " + key)
    b, l = [pd.read_csv(root/f"2026-12-31-ncaabb-{i}-weeks.csv", float_precision="round_trip")
            for i in (22, 23)]
    fields = ["year", "week", "n_t", "n_a", "mass"]
    pd.testing.assert_frame_equal(b[fields], l[fields])
    shifts = pd.read_csv(root/"2027-01-01-ncaabb-02-effects.csv").query("term=='total'")
    dist = {}
    for year, g in b.groupby("year"):
        if len(g) != 21 or not g.week.is_unique:
            raise ValueError("invalid calendar")
        x = np.column_stack([(w.total_t-w.total_a).loc[g.index] for w in (b, l)])
        dist[year] = distribution(g.mass.to_numpy(), x)
    rows = []
    a, ma, na = dist[2025]
    for base in (2024, 2023):
        h, mh, nh = dist[base]
        for i, score in enumerate(scores):
            r = shifts.query("base == @base and score == @score").iloc[0]
            rows.append(dict(base=base, score=score, later_states=na, earlier_states=nh,
                             paired_tail=r.nonpositive/r.draws,
                             **bounds(a[i], h[i], ma+mh-ma*mh)))
    return pd.DataFrame(rows)
