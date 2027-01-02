"""M4a. Restore the M3z week and price masses to the M4 centered sums."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_known_correlation as m4
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import require

PINS = {
    "effects": "6e75468f23a0978e6168d95a5f7f16f33ea8ae554424689fa5add53055935c24",
    "omissions": "a8298de96bae8398f60daba78af020daed5721e58d1ace8354ffd27c8bd9cca4",
    "weekly": "c0e3185a56de969be96355e41a94ecfa21d30eb6b30830ddd4c349e592bbde4f",
}


def restore(table, full):
    keys = ["week", "equal"]
    require(table[keys].equals(full[keys]), "misaligned weeks")
    n, target = table.games.to_numpy(), full.games.to_numpy()
    require((target >= n).all() and np.array_equal(n > 0, target > 0), "unsupported cell")
    factor = np.divide(target, n, out=np.zeros_like(n, dtype=float), where=n > 0)
    result = table.assign(retained=n, games=target, multiplier=factor)
    for col in ["cross", "pp", "yy"]:
        result[col] = table[col]*factor
    return result


def differences(a, b):
    require(a.shape == b.shape == (10023, 6), "season samples")
    return np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])


def analyze(x, base, repo=Path(".")):
    prior = m4.analyze(x, base, repo)
    root = repo/"docs/research/implementations"
    for (name, digest), frame in zip(PINS.items(), prior, strict=True):
        data = (root/f"2026-12-27-ncaabb-00-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M4 "+name)
    rng = np.random.default_rng(27052025)
    original, restored, blocks = {}, {}, []
    for year, g in x.groupby("season"):
        draws = rng.integers(22, size=(10000, 22))
        t = prior[2].query("season == @year").reset_index(drop=True)
        weighted = restore(t, m4.weekly(g))
        blocks.append(weighted)
        original[year] = m4.resample(t, draws)
        restored[year] = m4.resample(weighted, draws)
        ref = m4.m3z.samples(g, draws)[1]
        for mix, values in restored[year].items():
            match(-2*values[:, 1], ref[mix, "v4"][:, 1])
            match(-values[:, 1], ref[mix, "midpoint"][:, 1])
    weekly = pd.concat(blocks, ignore_index=True)
    require(weekly.games.sum() == 10233 and weekly.retained.sum() == 10007
            and (weekly.retained > 0).sum() == 85, "cell coverage")
    stats, omissions = [], []
    for mix, a in restored[2022].items():
        b = restored[2023][mix]
        delta = differences(a, b)
        old = differences(original[2022][mix], original[2023][mix])
        paired = delta-old
        match(paired, differences(a-original[2022][mix], b-original[2023][mix]))
        baseline = prior[0].query("mix == @mix").set_index("term").loc[m4.TERMS]
        deleted = prior[1].query("mix == @mix")
        match(old[0], baseline.change)
        match(old[10001:], deleted[m4.TERMS].to_numpy())
        for k, term in enumerate(m4.TERMS):
            row = dict(mix=mix, term=term, baseline_change=old[0,k])
            for label, v in [("season_2022", a[:, k]), ("season_2023", b[:, k]),
                             ("change", delta[:, k]), ("paired", paired[:, k])]:
                row[label] = v[0]
                row[label+"_lo"], row[label+"_hi"] = np.quantile(v[1:10001], [.025, .975])
            d = delta[10001:, k]
            stats.append(dict(**row, negative=(d < 0).sum(), omit_min=d.min(), omit_max=d.max()))
        out = deleted[["omitted_season", "omitted_week", "mix"]].copy()
        out[m4.TERMS] = delta[10001:]
        out[["paired_"+t for t in m4.TERMS]] = paired[10001:]
        omissions.append(out)
    return pd.DataFrame(stats), pd.concat(omissions, ignore_index=True), weekly
