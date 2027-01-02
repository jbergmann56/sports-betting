"""M3w. Direct contrast and symmetric attribution of M3v historical changes."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_alignment as m3s
from scripts.research.ncaabb import spread_week_prices as m3v
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import require

PINS = {
    "effects": "6ee798d0cc081a874e58b6475a40bb63309efd773ee6c97855767c582a8a6769",
    "omissions": "e28cefb7c7c40739e1feaf7cc961b2a625dd2e3c62631d2f3ddd25db3ed0cee3",
}


def sample(table, draws):
    values = m3v.split(table, draws)["observed"]
    n = table.games.to_numpy().reshape(22, 2)
    sizes = np.vstack([n.sum(axis=0), n[draws].sum(axis=1), n.sum(axis=0)-n])
    require((sizes > 0).all(), "empty price stratum")
    share = sizes/sizes.sum(axis=1, keepdims=True)
    rates = values[:, -2:]
    match(share*rates, values[:, :2])
    return np.column_stack([share, rates])


def changes(before, after):
    """Columns are two group shares followed by per-game covariance terms."""
    require(before.shape == after.shape and before.ndim == 2 and before.shape[1] == 4,
            "unpaired samples")
    s0, r0 = np.hsplit(before, 2)
    s1, r1 = np.hsplit(after, 2)
    for s in (s0, s1):
        require((s > 0).all(), "missing group")
        match(s.sum(axis=1), 1)
    rate = (r1-r0)*(s1+s0)/2
    share = (s1-s0)*(r1+r0)/2
    total = s1*r1-s0*r0
    match(rate+share, total)
    gap = (r1[:, 0]-r1[:, 1])-(r0[:, 0]-r0[:, 1])
    out = {"equal_minus_unequal_change": gap}
    for k, group in enumerate(("equal", "unequal")):
        out[group+"_change"] = r1[:, k]-r0[:, k]
        out[group+"_share_change"] = s1[:, k]-s0[:, k]
    for name, a in (("rate_effect", rate), ("share_effect", share), ("contribution", total)):
        out["equal_"+name], out["unequal_"+name] = a.T
        out["combined_"+name] = a.sum(axis=1)
    return pd.DataFrame(out)


def analyze(x, base, repo=Path(".")):
    prior = m3v.analyze(x, base, repo)
    for (name, digest), frame in zip(PINS.items(), prior, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-26-ncaabb-04-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3v "+name)
    rng = np.random.default_rng(27052025)
    samples = {year: sample(m3s.weekly(g), rng.integers(22, size=(10000, 22)))
               for year, g in x.groupby("season")}
    a, b = samples[2022], samples[2023]
    # In the first 22 deletions only 2022 changes. In the last 22 only 2023 changes.
    paired = changes(np.vstack([a, np.repeat(a[:1], 22, axis=0)]),
                     np.vstack([b[:10001], np.repeat(b[:1], 22, axis=0), b[10001:]]))
    effects = prior[0].query("mix == 'observed'").set_index("term")
    old = prior[1].query("mix == 'observed'").reset_index(drop=True)
    checks = {"equal_change": "equal_rate", "unequal_change": "unequal_rate",
              "combined_contribution": "within_groups", "equal_contribution": "equal_contribution",
              "unequal_contribution": "unequal_contribution"}
    stats = []
    for term, col in paired.items():
        v = col.to_numpy()
        lo, hi = np.quantile(v[1:10001], [.025, .975])
        d = v[10001:]
        if term in checks:
            key = checks[term]
            match([v[0], lo, hi], effects.loc[key, ["change", "change_lo", "change_hi"]].to_numpy(dtype=float))
            match(d, old[key])
        stats.append(dict(term=term, change=v[0], lo=lo, hi=hi, negative=(d < 0).sum(),
                          positive=(d > 0).sum(), omit_min=d.min(), omit_max=d.max()))
    omissions = old[["omitted_season", "omitted_week"]].copy()
    omissions[paired.columns] = paired.iloc[10001:].to_numpy()
    return pd.DataFrame(stats), omissions
