"""M5d.8. Reference sensitivity and symmetric decomposition of historical Brier changes."""
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_joint_mix as jm
from scripts.research.ncaabb.spread_price_mix import require

KEYS = ("changes", "components", "omissions")
YEARS = (2022, 2023)
N = 10000


def season(weekly, grid, year, rng):
    parts = []
    for group in jm.GROUPS:
        w = weekly[(weekly.season == year) & (weekly.group == group)]
        require(len(w) == 21 and np.array_equal(w.week, grid.week), "week order")
        parts.append(w[["games", *jm.TERMS]].to_numpy())
    data = np.stack(parts, axis=1)
    jm.cv.match(data[:, :, 0].sum(axis=1), grid.all_books)
    jm.cv.match(data[:, :, 1] - data[:, :, 2], data[:, :, 3])
    require((data[:, :, 0] >= 0).all(), "negative count")
    ix = rng.integers(21, size=(N, 21))
    full = data.sum(axis=0)
    totals = np.concatenate([full[None], data[ix].sum(axis=1), full-data])
    observed, pooled, means = jm.standardize(totals)
    counts = totals[:, :, :1]
    shares = counts/counts.sum(axis=1, keepdims=True)
    jm.cv.match((means*shares).sum(axis=1), observed)
    jm.cv.match((means*jm.WEIGHTS[None, :, None]).sum(axis=1), pooled)
    # Synchronize the last 42 rows so only one year loses a week at a time.
    keep = np.arange(N+1, N+22)
    zero = np.zeros(21, dtype=int)
    tail = (keep, zero) if year == YEARS[0] else (zero, keep)
    rows = np.concatenate((np.arange(N+1), *tail))
    return shares[rows], means[rows], observed[rows], full[:, 0]


def stats(series):
    omitted = series[N+1:]
    require(len(omitted) == 42 and np.isfinite(series).all(), "invalid series")
    point, lo, hi = jm.bv.estimates(series)
    return dict(change=point, lo=lo, hi=hi, positive=int((omitted > 0).sum()),
                negative=int((omitted < 0).sum()), omit_min=omitted.min(), omit_max=omitted.max())


def summarize(prior):
    effects, omissions, weekly, coverage = prior
    out = omissions[["season", "week", "all_books"]].copy()
    rng = np.random.default_rng(27052025)
    (a, x, obs_a, na), (b, y, obs_b, nb) = [
        season(weekly, out[out.season == year], year, rng) for year in YEARS]
    jm.cv.match(na+nb, jm.COUNTS)
    for year, n in zip(YEARS, (na, nb)):
        jm.cv.match(coverage[coverage.season == year].set_index("group").loc[
            list(jm.GROUPS), "games"], n)
    # Reference vectors stay fixed, including during resampling and deletions.
    refs = {"fixed_2022": a[0], "pooled": jm.WEIGHTS[:, None], "fixed_2023": b[0]}
    changes = {"observed": obs_b-obs_a}
    for key, ref in refs.items():
        changes[key] = (ref*(y-x)).sum(axis=1)
    for key in ("fixed_2022", "fixed_2023"):
        changes[key+"_minus_pooled"] = changes[key]-changes["pooled"]
    # Kitagawa decomposition uses each replicate's own population shares.
    within = (a+b)*(y-x)/2
    mix = (b-a)*(x+y)/2
    jm.cv.match(within+mix, b*y-a*x)
    changes["within"] = within.sum(axis=1)
    changes["composition"] = mix.sum(axis=1)
    jm.cv.match(changes["within"]+changes["composition"], changes["observed"])
    jm.cv.match(changes["within"][0], (changes["fixed_2022"][0]+changes["fixed_2023"][0])/2)
    rows, components = [], []
    for key, values in changes.items():
        jm.cv.match(values[:, 0]-values[:, 1], values[:, 2])
        for j, term in enumerate(jm.TERMS):
            s = stats(values[:, j])
            if key in ("pooled", "observed"):
                prev = "fixed" if key == "pooled" else key
                check = effects[(effects.method == prev) & (effects.term == term)]
                jm.cv.match(check[["change", "change_lo", "change_hi"]].to_numpy(),
                            [s["change"], s["lo"], s["hi"]])
                jm.cv.match(omissions[prev+"_"+term], values[N+1:, j])
            rows.append(dict(method=key, term=term, **s))
            out[key+"_"+term] = values[N+1:, j]
    for i, group in enumerate(jm.GROUPS):
        for key, mat in (("within", within), ("composition", mix)):
            components.append(dict(group=group, component=key, n_2022=int(na[i]), n_2023=int(nb[i]),
                                   share_2022=a[0, i, 0], share_2023=b[0, i, 0],
                                   gap_2022=x[0, i, 2], gap_2023=y[0, i, 2],
                                   **stats(mat[:, i, 2])))
    return pd.DataFrame(rows), pd.DataFrame(components), out


def analyze(package, repo=Path(".")):
    prior = jm.analyze(package, repo)
    for key, frame in zip(jm.KEYS, prior, strict=True):
        path = repo/"docs/research/implementations"/f"2026-12-28-ncaabb-04-{key}.csv"
        require(path.read_bytes() == frame.to_csv(index=False).encode(), "04:00 checkpoint")
    return summarize(prior)
