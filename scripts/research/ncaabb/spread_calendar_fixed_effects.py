"""M7g. Compare pooled-count and week fixed-effect weighting on identical games."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_confidence as a
from scripts.research.ncaabb import spread_calendar_week_mix as f
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "coverage", "omissions")


def weights(w):
    n = w[["nt", "na"]].to_numpy(float)
    require((n >= 0).all() and (n == np.floor(n)).all() and np.isfinite(n).all(),
            "invalid group size")
    shared = (n > 0).all(axis=1)
    require(shared.any(), "no shared weeks")
    z = n[shared]
    return shared, z.prod(axis=1)/z.sum(axis=1)


def concentration(w):
    shared, mass = weights(w)
    weeks = w[shared].reset_index(drop=True)
    for col, label in (("nt", "toward"), ("na", "away")):
        n = weeks[col].to_numpy()
        individual = mass/mass.sum()/n
        a.cv.match(individual@n, 1.)
        yield dict(group=label, weeks=len(n), games=n.sum(), max_weight=individual.max(),
                   max_week=weeks.week.iloc[individual.argmax()],
                   multiplier=individual.max()*n.sum(), effective_n=1/((individual**2)@n))


def slope(w, freq, score):
    shared, mass = weights(w)
    h = w[shared]
    diff = (h[score+"_t"]/h.nt-h[score+"_a"]/h.na).to_numpy()
    den = freq[:, shared]@mass
    return np.divide(freq[:, shared]@(mass*diff), den, out=np.full(len(freq), np.nan), where=den > 0)


def regression(g, grid, freq, score, w):
    """Demean the game-level indicator and paired loss by Monday week."""
    p, q = g.v4, g.broader
    same = (p-.5)*(q-.5) > 0
    reduced = (p-.5).abs() > (q-.5).abs()
    change = (q-p)*(p+q-2*g.y) if score == "brier" else np.log(
        p.where(g.y == 1, 1-p)/q.where(g.y == 1, 1-q))
    frame = pd.DataFrame(dict(x=reduced.astype(float), y=change, week=g.week))
    frame = frame[same & p.ne(q)]
    counts = frame.groupby("week").x.agg(["size", "sum"]).reindex(grid, fill_value=0)
    a.cv.match(counts["sum"], w.nt)
    a.cv.match(counts["size"]-counts["sum"], w.na)
    frame = frame[frame.week.isin(w.week[weights(w)[0]])]
    d = frame[["x", "y"]]-frame.groupby("week")[["x", "y"]].transform("mean")
    blocks = d.mul(d.x, axis=0).groupby(frame.week).sum().reindex(grid, fill_value=0)
    xx, xy = (freq@blocks.to_numpy()).T
    result = np.divide(xy, xx, out=np.full(len(freq), np.nan), where=xx > 0)
    a.cv.match(result[0], np.linalg.lstsq(d[["x"]], d.y, rcond=None)[0][0])
    return result


def analyze(package, repo=Path(".")):
    base = repo/"docs/research/implementations"
    path = base/"2026-12-30-ncaabb-02-weekly.csv"
    require(sha256(path.read_bytes()).hexdigest() == f.PIN, "M7e input")
    weekly = pd.read_csv(path, parse_dates=["week"])
    prior = pd.read_csv(base/"2026-12-30-ncaabb-03-effects.csv").set_index(["year","score","term"])
    g, grids, _ = a.cohort(package, repo)
    rng = np.random.default_rng(27052025)
    rows, audit, deletions = [], [], []
    for year in range(2022, 2026):
        draws = rng.integers(21, size=(10000, 21))
        if year == 2022:
            continue
        grid = grids[year]
        w = weekly[weekly.year == year].reset_index(drop=True)
        require(pd.DatetimeIndex(w.week).equals(grid), "grid")
        h = a.k.m.checked(g[g.season == year])
        freq = np.vstack([np.ones(21), [np.bincount(d, minlength=21) for d in draws],
                          1-np.eye(21)])
        audit.extend(dict(year=year, **r) for r in concentration(w))
        for score in ("brier", "log"):
            old = f.compare(w, freq, score).within.to_numpy()
            new = slope(w, freq, score)
            fitted = regression(h, grid, freq, score, w)
            np.testing.assert_allclose(new, fitted, rtol=0, atol=1e-12, equal_nan=True)
            table = pd.DataFrame(dict(m7f=old, fixed=new, shift=new-old))
            deletions.append(table.tail(21).assign(year=year, score=score, week=grid))
            for term in table:
                s = f.stats(table[term].to_numpy())
                if term == "m7f":
                    a.cv.match([s[k] for k in ("estimate", "low", "high")],
                               prior.loc[(year, score, "within"), ["estimate","low","high"]].to_numpy(float))
                rows.append(dict(year=year, score=score, term=term, **s))
    return pd.DataFrame(rows), pd.DataFrame(audit), pd.concat(deletions, ignore_index=True)
