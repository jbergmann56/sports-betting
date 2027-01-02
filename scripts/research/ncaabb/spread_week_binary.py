"""M3f. Compare within-week forecast gap ranks with binary covers and M3e."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_week_ranks as m3e
from scripts.research.ncaabb.spread_week_ranks import KEYS, STRATA, m3d, require, verified


def binary_ranks(g, ranked):
    """Keep the model gap ranks. Assign a single rank per binary result in each cell."""
    require(g.y.isin([0, 1]).all(), "invalid cover label")
    cells = [g.week, g.equal]
    by_cell = g.y.groupby(cells)
    y = (by_cell.rank(method="average")-0.5)/by_cell.transform("size")-0.5
    require(y.groupby([*cells, g.y]).nunique().eq(1).all(), "broken ties")
    require(y[g.equal].equals(ranked.y[g.equal]), "equal-price ranks changed")
    require(np.allclose(y, (g.y-by_cell.transform("mean"))/2, atol=1e-12, rtol=0),
            "binary midrank identity")
    return ranked.assign(y=y)


def changes(a, b):
    return b[:10001]-a[:10001], np.concatenate([b[0]-a[10001:], b[10001:]-a[0]])


def analyze(x, base, repo=Path(".")):
    prior, old_omit = m3e.analyze(x, base, repo)
    for name, frame, digest in (
        ("ranks", prior, "7458a00155f9d453c715e130ddf816d7f27c2c1e4d5a51c725ce1d72d2e717bd"),
        ("omissions", old_omit, "bbdda8da7bedfafecf954dc7954bc9499584f26ed3d84a79787a8870225a937d"),
        ("pairs", m3e.pair_audit(x), "db2de2437904f5c6c21b1e2cc17e99a064315987fc8511b18fc775b9f178d7d4"),
    ):
        path = repo/f"docs/research/implementations/2026-12-21-ncaabb-04-{name}.csv"
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest and
                frame.to_csv(index=False).encode() == path.read_bytes(), "M3e "+name)
    rng, ref_rng = (np.random.default_rng(27052025) for _ in range(2))
    binary, ref, calendar = {}, {}, []
    for season, g in x.groupby("season"):
        weeks = sorted(g.week.unique())
        ranked = m3e.centered_ranks(g)
        new = m3d.moments(binary_ranks(g, ranked), weeks, rng)
        old = m3d.moments(ranked, weeks, ref_rng)
        require(np.array_equal(new[:, 0], old[:, 0]), "equal-price replication")
        require(np.array_equal(new[..., 1], old[..., 1]), "forecast variances")
        binary[season], ref[season] = m3d.correlation(new), m3d.correlation(old)
        calendar.extend((season, w.date().isoformat()) for w in weeks)

    a, b = binary[2022], binary[2023]
    delta, omitted = changes(a, b)
    before, previous = changes(ref[2022], ref[2023])
    deletions = pd.DataFrame(calendar, columns=["season", "week_start"])
    require(deletions.equals(old_omit[["season", "week_start"]]), "M3e dates")
    require(np.array_equal(previous[:, 2], old_omit[list(KEYS)].to_numpy()), "M3e deletions")
    rows = []
    for s, label in enumerate(STRATA):
        for k, key in enumerate(KEYS):
            old = prior[(prior.prices == label) & (prior.forecast == key)].iloc[0]
            row = dict(prices=label, forecast=key, m3e_change=old.change)
            require(np.isclose(before[0,s,k], old.change, equal_nan=True, atol=1e-12, rtol=0),
                    "M3e point")
            for field, values in (("rho_2022", a), ("rho_2023", b), ("change", delta),
                                  ("paired_difference", delta-before)):
                v = values[:10001, s, k]
                row[field] = v[0]
                row[field+"_draws"] = np.isfinite(v[1:]).sum()
                row[field+"_lo"], row[field+"_hi"] = (
                    np.quantile(v[1:], [.025, .975]) if np.isfinite(v).all() else (np.nan, np.nan))
            v = omitted[:, s, k]
            row.update(omit_min=v.min(), omit_max=v.max(), valid_omissions=np.isfinite(v).sum(),
                       negative_omissions=(v < 0).sum())
            if label == "fixed":
                deletions[key] = v
                deletions[key+"_paired_difference"] = v-previous[:, s, k]
            rows.append(row)
    return pd.DataFrame(rows), deletions
