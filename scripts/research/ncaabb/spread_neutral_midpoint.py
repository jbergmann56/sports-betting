"""M3p. Isolate side-price information at a fixed 50% V4 weight."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_market_midpoint as m3o
from scripts.research.ncaabb.spread_price_mix import METRICS, require

PINS = {
    "effects": "d948c47e3cd7c32f5665e192b17602007ed3ab3dfdd801d6da869fd3ac0f77b1",
    "weekly": "71a0e8e48d904d229757cc880bbbdc25036dd42af99b9ba3351ed8be47f6d050",
    "omissions": "6166e5d6283cd4a91d05fab89ded5bbe6bae5bdf90f6b6eedc80ebc88e07edbc",
}


def neutral_blocks(g):
    require(g.market.eq(.5).equals(g.equal), "market and price group disagree")
    # Keep the original price groups even when replacing the market probability.
    return m3o.midpoint_blocks(g.assign(market=.5))


def analyze(x, base, repo=Path(".")):
    previous = m3o.analyze(x, base, repo)
    for (key, digest), frame in zip(PINS.items(), previous, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-22-ncaabb-05-{key}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3o "+key)
    rng = np.random.default_rng(27052025)
    results, weekly, omissions = [], [], []
    for year, g in x.groupby("season"):
        old = previous[1].loc[previous[1].season == year].reset_index(drop=True)
        table = neutral_blocks(g)
        keys = ["week_start", "prices", "games"]
        require(table[keys].equals(old[keys]), "changed sample")
        eq = table.prices.eq("equal")
        require(table[eq].equals(old[eq]), "equal-price weekly losses changed")
        weekly.append(table)
        draws = rng.integers(22, size=(10000, 22))
        market = m3o.resample(old, draws)
        refs = m3o.m3n.resample(m3o.m3n.block_sums(g), draws)
        for mix, neutral in m3o.resample(table, draws).items():
            actual = market[mix]
            # Rearranged Brier identity for the two midpoints, with shared V4.
            delta = actual[:, :2]-neutral[:, :2]
            if mix == "equal":
                require(np.all(delta == 0), "equal-price contrast")
            m3o.match(delta[:, 0], (refs[mix][:, 4]-.25)/2-(actual[:, 2]-neutral[:, 2])/4)
            for k, metric in enumerate(METRICS):
                v = delta[:, k]
                lo, hi = np.quantile(v[1:10001], [.025, .975])
                d = v[10001:]
                results.append(dict(season=year, mix=mix, metric=metric,
                                    market_midpoint=actual[0, k], neutral_midpoint=neutral[0, k],
                                    delta=v[0], lo=lo, hi=hi, negative=(d < 0).sum(),
                                    omit_min=d.min(), omit_max=d.max()))
            omissions.append(pd.DataFrame(dict(season=year, mix=mix, week_start=sorted(g.week.unique()),
                                               brier=delta[10001:, 0], logloss=delta[10001:, 1])))
    return pd.DataFrame(results), pd.concat(weekly, ignore_index=True), pd.concat(omissions, ignore_index=True)
