"""M7f. Standardize M7e confidence groups to their combined weekly distribution."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_calendar_sensitivity import summarize
from scripts.research.ncaabb.spread_week_blocks import require

PIN = "33665213cbc172f6d60ed2cdcc933e5fa2331975fd06abb9207dba7a379b549f"
KEYS = ("effects", "coverage", "omissions")


def compare(w, freq, score):
    n = w[["nt", "na"]].to_numpy(float)
    sums = w[[score+"_t", score+"_a"]].to_numpy(float)
    require(np.isfinite(sums).all() and (n >= 0).all() and (n == np.floor(n)).all()
            and (n.sum(axis=1) <= w.n).all() and (sums[n == 0] == 0).all(), "group totals")
    shared = (n > 0).all(axis=1)
    require(shared.any(), "no common weeks")
    keep = freq[:, shared]
    sizes = n[shared].sum(axis=1)
    # Undefined resamples stay missing. Preserve the original order and draw count.
    def ratio(x, y):
        return np.divide(x, y, out=np.full_like(x, np.nan, dtype=float), where=y > 0)

    def difference(x):
        return x[:, 0]-x[:, 1]

    full = difference(ratio(freq@sums, freq@n))
    raw = difference(ratio(keep@sums[shared], keep@n[shared]))
    standardized = ratio((keep*sizes)@(sums[shared]/n[shared]), (keep@sizes)[:, None])
    within = difference(standardized)
    return pd.DataFrame(dict(full=full, restriction=raw-full, raw=raw,
                             toward=standardized[:, 0], away=standardized[:, 1],
                             within=within, shift=within-raw))


def coverage(w):
    both = w[(w.nt > 0) & (w.na > 0)]
    count = both.nt+both.na
    for k in ("nt", "na"):
        weight = count/count.sum()/both[k]
        yield dict(group="toward" if k == "nt" else "away", weeks=len(both),
                   retained=both[k].sum(), excluded=w[k].sum()-both[k].sum(),
                   max_weight=weight.max(), max_week=both.week.loc[weight.idxmax()],
                   multiplier=weight.max()*both[k].sum(),
                   effective_n=1/((weight**2)*both[k]).sum())


def stats(x):
    require(len(x) == 10022 and np.isfinite(x[0]), "invalid sample")
    missing = int((~np.isfinite(x[1:10001])).sum())
    omitted = int((~np.isfinite(x[-21:])).sum())
    if missing or omitted:
        return dict(estimate=x[0], undefined_draws=missing, undefined_omissions=omitted,
                    supported=False)
    return dict(undefined_draws=0, undefined_omissions=0, **summarize(x))


def analyze(repo=Path(".")):
    base = repo/"docs/research/implementations/2026-12-30-ncaabb-02"
    path = Path(str(base)+"-weekly.csv")
    require(sha256(path.read_bytes()).hexdigest() == PIN, "M7e input")
    weekly = pd.read_csv(path, parse_dates=["week"])
    old = pd.read_csv(str(base)+"-effects.csv").set_index(["year", "score", "term"])
    omit = pd.read_csv(str(base)+"-omissions.csv")
    rng = np.random.default_rng(27052025)
    rows, counts, deletions = [], [], []
    for year in range(2022, 2026):
        draws = rng.integers(21, size=(10000, 21))
        if year == 2022:
            continue
        w = weekly[weekly.year == year].reset_index(drop=True)
        grid = pd.date_range(w.week.min(), periods=21, freq="W-MON")
        require(pd.DatetimeIndex(w.week).equals(grid), "calendar")
        freq = np.vstack([np.ones(21), [np.bincount(d, minlength=21) for d in draws],
                          1-np.eye(21)])
        counts.extend(dict(year=year, **c) for c in coverage(w))
        for score in ("brier", "log"):
            t = compare(w, freq, score)
            s = stats(t.full.to_numpy())
            np.testing.assert_allclose([s[k] for k in ("estimate", "low", "high")],
                                       old.loc[(year, score, "per_game"), ["estimate","low","high"]].to_numpy(float),
                                       rtol=0, atol=1e-12)
            prior = omit[(omit.year == year) & (omit.score == score)]
            np.testing.assert_allclose(t.full.tail(21), prior.per_game, rtol=0, atol=1e-12)
            deletions.append(t.tail(21).assign(year=year, score=score, week=grid))
            for term in t:
                rows.append(dict(year=year, score=score, term=term, **stats(t[term].to_numpy())))
    return pd.DataFrame(rows), pd.DataFrame(counts), pd.concat(deletions, ignore_index=True)
