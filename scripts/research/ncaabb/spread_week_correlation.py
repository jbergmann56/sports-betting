"""M3d. Within-week correlations at fixed equal and unequal price shares."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_week_alignment as m3c
from scripts.research.ncaabb.spread_week_alignment import KEYS, STRATA, WEIGHTS, require, verified


def moments(g, weeks, rng):
    """Return (covariance, gap variance, outcome residual variance) by draw, group and forecast."""
    n = len(weeks)
    ix = rng.integers(n, size=(10000, n))
    groups = []
    for mask in (g.equal, ~g.equal):
        z = g[mask]
        r = z.y-z.market
        r = r-r.groupby(z.week).transform("mean")
        forecasts = []
        for key in KEYS:
            d = z[key]-z.market
            d = d-d.groupby(z.week).transform("mean")
            stats = pd.DataFrame(dict(n=1, dr=d*r, dd=d*d, rr=r*r))
            weekly = stats.groupby(z.week).sum().reindex(weeks, fill_value=0).to_numpy()
            total = weekly.sum(axis=0)
            sums = np.vstack([total, weekly[ix].sum(axis=1), total-weekly])
            require((sums[:, 0] > 0).all(), "empty stratum")
            forecasts.append(sums[:, 1:]/sums[:, :1])
        groups.append(np.stack(forecasts, axis=1))
    # Pool the three moments before normalizing. A constant within one group is allowed.
    groups.append(WEIGHTS[0]*groups[0]+WEIGHTS[1]*groups[1])
    return np.stack(groups, axis=1)


def correlation(stats):
    cov, dd, rr = np.moveaxis(stats, -1, 0)
    require(np.isfinite(stats).all() and (dd >= 0).all() and (rr >= 0).all(), "invalid moments")
    den = np.sqrt(dd*rr)
    rho = np.divide(cov, den, out=np.full_like(den, np.nan), where=den > 0)
    require((np.abs(rho[den > 0]) <= 1+1e-12).all(), "invalid correlation")
    return rho


def analyze(x, base, repo=Path(".")):
    for name, frame, digest in zip(
        ("alignment", "omissions"), m3c.analyze(x, base, repo),
        ("e5f9db772bd1e656e4046bce4cf3669799a75e09aa9f621d9243857f61e6d9d6",
         "4c979e3a2ac104fe2aaf817e5ad1236be286f678288848a08bf59358d6f41498"),
        strict=True,
    ):
        path = repo/f"docs/research/implementations/2026-12-21-ncaabb-02-{name}.csv"
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest and
                frame.to_csv(index=False).encode() == path.read_bytes(), "M3c "+name)
    rng, ref_rng = (np.random.default_rng(27052025) for _ in range(2))
    calendar, samples, points = [], {}, {}
    for season, g in x.groupby("season"):
        weeks, ref = m3c.split(g, ref_rng)
        stats = moments(g, weeks, rng)
        require(np.allclose(-2*stats[..., 0], ref[..., 0], atol=1e-12, rtol=0), "M3c covariance")
        points[season] = stats[0]
        samples[season] = correlation(stats)
        calendar.extend((season, week.date().isoformat()) for week in weeks)
    a, b = samples[2022], samples[2023]
    delta = b[:10001]-a[:10001]
    omitted = np.concatenate([b[0]-a[10001:], b[10001:]-a[0]])
    deletions = pd.DataFrame(calendar, columns=["season", "week_start"])
    rows = []
    for s, label in enumerate(STRATA):
        for k, key in enumerate(KEYS):
            row = dict(prices=label, forecast=key)
            for season, point in points.items():
                cov, dd, rr = point[s, k]
                row[f"cov_{season}"] = cov
                row[f"gap_sd_{season}"] = np.sqrt(dd)
                row[f"residual_sd_{season}"] = np.sqrt(rr)
            for field, values in (("rho_2022", a), ("rho_2023", b), ("change", delta)):
                v = values[:10001, s, k]
                row[field] = v[0]
                n = np.isfinite(v[1:]).sum()
                row[field+"_draws"] = n
                # Withhold intervals if any draw lacks variation.
                row[field+"_lo"], row[field+"_hi"] = (
                    np.quantile(v[1:], [.025, .975]) if n == 10000 else (np.nan, np.nan))
            v = omitted[:, s, k]
            row.update(omit_min=v.min(), omit_max=v.max(), valid_omissions=np.isfinite(v).sum(),
                       negative_omissions=(v < 0).sum())
            rows.append(row)
            if label == "fixed":
                deletions[key] = v
    return pd.DataFrame(rows), deletions
