"""M3h. Split within-week AUC changes into untied ordering and share effects."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_week_auc as m3g
from scripts.research.ncaabb.spread_week_auc import KEYS, STRATA, WEIGHTS, require, verified

TERMS = ("ordering", "share", "total")


def ratio(num, den):
    return np.divide(num, den, out=np.full_like(num, np.nan, dtype=float), where=den > 0)


def masses(g, weeks, rng):
    """Return untied and correctly ordered fractions of all opposite-outcome pairs."""
    n = len(weeks)
    ix = rng.integers(n, size=(10000, n))
    freq = np.ones((10001+n, n), dtype=int)
    freq[1:10001] = 0
    np.add.at(freq, (np.arange(1, 10001)[:, None], ix), 1)
    freq[10001:] -= np.eye(n, dtype=int)
    groups = []
    for mask in (g.equal, ~g.equal):
        z = g[mask]
        series = []
        for key in KEYS:
            weekly = np.array([m3g.counts(z[z.week == w], key) for w in weeks])
            pairs, wins, ties, _ = (freq @ weekly).T
            require((pairs > 0).all(), "no supported pairs")
            series.append(np.stack([(pairs-ties)/pairs, wins/pairs], axis=-1))
        groups.append(np.stack(series, axis=1))
    groups.append(WEIGHTS[0]*groups[0]+WEIGHTS[1]*groups[1])
    return np.stack(groups, axis=1)


def split(left, right):
    """Symmetric decomposition within each price group, then weight contributions."""
    u, w = left[:, :2, :, 0], left[:, :2, :, 1]
    v, z = right[:, :2, :, 0], right[:, :2, :, 1]
    p, q = ratio(w, u), ratio(z, v)
    both_tied = (u == 0) & (v == 0)
    # Both terms have zero mass when neither season ever differentiates a pair.
    # Conditional accuracy remains undefined. One-sided absence stays undefined.
    order = np.where(both_tied, 0., (u+v)*(q-p)/2)
    share = np.where(both_tied, 0., (v-u)*(p+q-1)/2)
    terms = np.stack([order, share, z-w-(v-u)/2], axis=-1)
    pooled = WEIGHTS[0]*terms[:, 0]+WEIGHTS[1]*terms[:, 1]
    return np.concatenate([terms, pooled[:, None]], axis=1)


def analyze(x, base, repo=Path(".")):
    pins = {
        "auc": "d666d76c7b5b9a7d0167618ea0ea4d1e18d8193a68631599d67650a7ebb38644",
        "support": "7458845b6f84e538c0532657331736136618b6963121fbe1340247cc60979b9b",
        "omissions": "68cf23811622ed46a3bd9a5810cbadd78aaa6ac918db41bee21d72ed5fd9b64a",
    }
    for (name, digest), frame in zip(pins.items(), m3g.analyze(x, base, repo), strict=True):
        path = repo/f"docs/research/implementations/2026-12-21-ncaabb-06-{name}.csv"
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest and
                frame.to_csv(index=False).encode() == path.read_bytes(), "M3g "+name)

    rng, ref_rng = (np.random.default_rng(27052025) for _ in range(2))
    reference = m3g.m3f.m3e.pair_audit(x).set_index(["season", "equal"])
    calendar, samples, auc = [], {}, {}
    for year, g in x.groupby("season"):
        weeks, auc[year] = m3g.season_auc(g, ref_rng, reference, [])
        s = samples[year] = masses(g, weeks, rng)
        require(np.allclose(.5+s[..., 1]-.5*s[..., 0], auc[year], atol=1e-12, rtol=0),
                "M3g seasonal AUC")
        calendar.extend((year, w.date().isoformat()) for w in weeks)
    a, b = samples[2022], samples[2023]
    draws = split(a[:10001], b[:10001])
    omitted = np.concatenate([split(a[10001:], b[:1]), split(a[:1], b[10001:])])
    for values, ref in zip((draws, omitted), m3g.m3f.changes(auc[2022], auc[2023]), strict=True):
        require(np.allclose(values[..., 2], ref, atol=1e-12, rtol=0), "AUC difference")
        require(np.allclose(values[..., :2].sum(axis=-1), ref, atol=1e-12, rtol=0),
                "component reconciliation")

    deletions = pd.DataFrame(calendar, columns=["season", "week_start"])
    rows = []
    for i, label in enumerate(STRATA):
        for k, key in enumerate(KEYS):
            row = dict(prices=label, forecast=key)
            for year, vals in samples.items():
                u, w = vals[:10001, i, k].T
                p = ratio(w, u)
                row[f"untied_{year}"] = u[0]
                row[f"accuracy_{year}"] = p[0]
                row[f"accuracy_draws_{year}"] = np.isfinite(p[1:]).sum()
                row[f"accuracy_lo_{year}"], row[f"accuracy_hi_{year}"] = (
                    np.quantile(p[1:], [.025, .975]) if np.isfinite(p).all() else (np.nan, np.nan))
            for j, name in enumerate(TERMS):
                v, d = draws[:, i, k, j], omitted[:, i, k, j]
                row[name] = v[0]
                row[name+"_lo"], row[name+"_hi"] = np.quantile(v[1:], [.025, .975])
                row[name+"_negative"] = int((d < 0).sum())
                row[name+"_min"], row[name+"_max"] = d.min(), d.max()
                if label == "fixed":
                    deletions[key+"_"+name] = d
            rows.append(row)
    return pd.DataFrame(rows), deletions
