"""M3e. Pool within-week fractional midrank moments at fixed price shares."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_week_correlation as m3d
from scripts.research.ncaabb.spread_week_correlation import KEYS, STRATA, require, verified


def centered_ranks(g):
    """One season. Rank before resampling so replicated weeks remain separate blocks."""
    require(g.season.nunique() == 1, "mixed seasons")
    gaps = g[[*KEYS, "y"]].sub(g.market, axis=0)
    require(np.isfinite(gaps).all().all(), "missing residual")
    cells = [g.week, g.equal]
    by_cell = gaps.groupby(cells)
    sizes = by_cell.y.transform("size")
    ranks = (by_cell.rank(method="average")-0.5).div(sizes, axis=0)-0.5
    require(ranks.groupby(cells).mean().abs().max().max() < 1e-12, "rank centering")
    # Already market-relative. A zero offset allows reuse of M3d's covariance engine.
    return ranks.assign(week=g.week, equal=g.equal, market=0.0)


def analyze(x, base, repo=Path(".")):
    for name, frame, digest in zip(
        ("correlations", "omissions"), m3d.analyze(x, base, repo),
        ("e488c394ec0cf087df0ed360875dd7b16744806e27c5e889e9ef9b8c0c444fb9",
         "3c9d0ed4baaf0fed7a4428fed52b501b374b728e287dd7a2a7dacba70137d581"),
        strict=True,
    ):
        path = repo/f"docs/research/implementations/2026-12-21-ncaabb-03-{name}.csv"
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest and
                frame.to_csv(index=False).encode() == path.read_bytes(), "M3d "+name)
    rng = np.random.default_rng(27052025)
    calendar, samples, points = [], {}, {}
    for season, g in x.groupby("season"):
        weeks = sorted(g.week.unique())
        require(len(weeks) == 22, "season coverage")
        stats = m3d.moments(centered_ranks(g), weeks, rng)
        samples[season] = m3d.correlation(stats)
        points[season] = stats[0]
        calendar.extend((season, week.date().isoformat()) for week in weeks)

    a, b = samples[2022], samples[2023]
    changes = b[:10001]-a[:10001]
    omitted = np.concatenate([b[0]-a[10001:], b[10001:]-a[0]])
    deletions = pd.DataFrame(calendar, columns=["season", "week_start"])
    rows = []
    for s, label in enumerate(STRATA):
        for k, key in enumerate(KEYS):
            row = dict(prices=label, forecast=key)
            for year, values in points.items():
                cov, dd, rr = values[s, k]
                row[f"cov_{year}"] = cov
                row[f"gap_var_{year}"] = dd
                row[f"residual_var_{year}"] = rr
            for field, values in (("rho_2022", a), ("rho_2023", b), ("change", changes)):
                v = values[:10001, s, k]
                row[field] = v[0]
                row[field+"_draws"] = np.isfinite(v[1:]).sum()
                row[field+"_lo"], row[field+"_hi"] = (
                    np.quantile(v[1:], [.025, .975]) if np.isfinite(v).all() else (np.nan, np.nan))
            v = omitted[:, s, k]
            row.update(omit_min=v.min(), omit_max=v.max(), valid_omissions=np.isfinite(v).sum(),
                       negative_omissions=(v < 0).sum())
            rows.append(row)
            if label == "fixed":
                deletions[key] = v
    return pd.DataFrame(rows), deletions


def pair_audit(x):
    """Count unordered pairs where the market orders games with the same outcome."""
    rows = []
    for (season, equal), g in x.groupby(["season", "equal"]):
        def pairs(keys):
            n = g.groupby(keys).size()
            return int((n*(n-1)//2).sum())

        total = pairs(["week"])
        same = pairs(["week", "y"])
        identical = pairs(["week", "y", "market"])
        ordered = same-identical
        # Within an outcome, the two differences for the half control both equal
        # minus the market difference. Check that no numerical ties are lost.
        z = g.assign(half_gap=g.half-g.market, residual=g.y-g.market)
        for column in ("half_gap", "residual"):
            n = z.groupby(["week", "y", column]).size()
            require(int((n*(n-1)//2).sum()) == identical, "price tie mismatch")
        rows.append(dict(season=season, equal=equal, games=len(g), pairs=total,
                         opposite_outcomes=total-same, same_outcome=same,
                         same_outcome_same_market=identical, same_outcome_ordered=ordered))
    return pd.DataFrame(rows)
