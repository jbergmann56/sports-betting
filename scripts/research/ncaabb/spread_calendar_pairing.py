"""M7i. Integrate out pairing of M7h's empirical season draws."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_season_shift as h
from scripts.research.ncaabb.spread_week_blocks import require

PIN = "f67aa7fee1d45cacc731be8965fff1687b18b8b2c7bfa13c1e0258d2ee3e0084"
BOUNDS = ("low_adj", "low", "high", "high_adj")
PROBS = np.array([.0125, .025, .975, .9875])


def product(x, y, batch=500):
    """Exact linear quantiles. Retain just the two tails of each running union."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    require(x.ndim == y.ndim == 1 and x.size and y.size and batch > 0, "layout")
    require(np.isfinite(x).all() and np.isfinite(y).all(), "incomplete draws")
    n = x.size*y.size
    rank = PROBS*(n-1)
    k = int(np.ceil(.025*(n-1)))+1
    count = 0
    tails = np.empty(0)
    for start in range(0, x.size, batch):
        block = (x[start:start+batch, None]-y).ravel()
        count += int(np.count_nonzero(block <= 0))
        values = np.concatenate((tails, block))
        if values.size > 2*k:
            values.partition((k-1, values.size-k))
            tails = np.concatenate((values[:k], values[-k:]))
        else:
            tails = values
    tails.sort()
    # Upper ranks count from the end. For tiny inputs the entire union survives.
    positions = np.where(rank < k, rank, rank-(n-len(tails)))
    bounds = np.interp(positions, np.arange(len(tails)), tails)
    return dict(pairs=n, nonpositive=count, fraction=count/n, **dict(zip(BOUNDS, bounds)))


def analyze(repo=Path(".")):
    root = repo/"docs/research/implementations"
    path = root/"2026-12-30-ncaabb-02-weekly.csv"
    reference = root/"2026-12-30-ncaabb-05-effects.csv"
    require(sha256(path.read_bytes()).hexdigest() == h.PINS["02-weekly"], "M7e")
    require(sha256(reference.read_bytes()).hexdigest() == PIN, "M7h")
    weekly = pd.read_csv(path)
    rng = np.random.default_rng(27052025)
    slopes = {}
    for year in range(2022, 2026):
        draws = rng.integers(21, size=(10000, 21))
        if year == 2022:
            continue
        w = weekly[weekly.year == year]
        freq = np.vstack([np.ones(21), [np.bincount(d, minlength=21) for d in draws],
                          1-np.eye(21)])
        for score in ("brier", "log"):
            slopes[year, score] = h.g.slope(w, freq, score)
    rows = []
    for ref in pd.read_csv(reference).itertuples():
        x, y = slopes[ref.year, ref.score], slopes[ref.base, ref.score]
        prior, _ = h.contrast(x, y)
        for key, val in prior.items():
            h.g.a.cv.match(val, getattr(ref, key))
        result = product(x[1:-21], y[1:-21])
        count, se = precision(x[1:-21], y[1:-21])
        require(count == result["nonpositive"], "cross-check")
        result["mc_se_fraction"] = se
        supported = ref.same_sign == ref.deletions and (
            result["low_adj"] > 0 if ref.shift > 0 else result["high_adj"] < 0)
        rows.append(dict(year=ref.year, base=ref.base, score=ref.score, shift=ref.shift,
                         old_fraction=ref.nonpositive/ref.draws,
                         **{"old_"+k: prior[k] for k in BOUNDS}, **result,
                         old_supported=ref.supported, supported=supported))
    return pd.DataFrame(rows)


def precision(x, y):
    """First-order Monte Carlo SE for independent vectors of bootstrap draws."""
    row = len(y)-np.searchsorted(np.sort(y), x, side="left")
    col = np.searchsorted(np.sort(x), y, side="right")
    require(len(x) > 1 and len(y) > 1 and row.sum() == col.sum(), "tail counts")
    se = np.sqrt((row/len(y)).var(ddof=1)/len(x)+(col/len(x)).var(ddof=1)/len(y))
    return int(row.sum()), se
