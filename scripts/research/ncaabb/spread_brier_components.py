"""M3r. Resolve the neutral midpoint's Brier difference from constant 50%."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_neutral_controls as m3q
from scripts.research.ncaabb import spread_market_midpoint as m3o
from scripts.research.ncaabb.spread_price_mix import WEIGHTS, require

PINS = {
    "effects": "750abb1ef54273c018b89b37c8bb8840a746217e6a96898a021ca76022cb7c54",
    "omissions": "a67ce577a413828fc6c7699ab765b33b84f3524a8caa93ff49002b0f13bbc48f",
}
TERMS = ["magnitude", "alignment", "excess"]


def components(p, y):
    require(np.isin(y, [0, 1]).all() and ((p >= 0) & (p <= 1)).all(), "invalid sample")
    d = p-.5
    terms = np.column_stack([d*d, 2*d*(y-.5), (p-y)**2-.25])
    m3o.match(terms[:, 0]-terms[:, 1], terms[:, 2])
    return terms


def weekly(g):
    p = (g.v4.to_numpy()+.5)/2
    data = pd.DataFrame(components(p, g.y.to_numpy()), columns=TERMS)
    data["games"] = 1
    data["week_start"] = g.week.to_numpy()
    data["prices"] = np.where(g.equal, "equal", "unequal")
    keys = ["week_start", "prices"]
    grid = pd.MultiIndex.from_product([sorted(g.week.unique()), ["equal", "unequal"]], names=keys)
    return data.groupby(keys).sum().reindex(grid, fill_value=0).reset_index().assign(season=g.season.iloc[0])


def resample(table, draws):
    cells = table[["games"]+TERMS].to_numpy().reshape(22, 2, 4)
    total = cells.sum(axis=0)
    sums = np.concatenate([total[None], cells[draws].sum(axis=1), total-cells])
    n = sums[:, :, :1]
    require((n > 0).all(), "unsupported price group")
    return dict(observed=sums[:, :, 1:].sum(axis=1)/n.sum(axis=1),
                fixed=((sums[:, :, 1:]/n)*WEIGHTS[None, :, None]).sum(axis=1))


def analyze(x, base, repo=Path(".")):
    previous = m3q.analyze(x, base, repo)
    for (key, digest), frame in zip(PINS.items(), previous, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-25-ncaabb-22-{key}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3q "+key)
    stats, blocks, omissions = [], [], []
    rng = np.random.default_rng(27052025)
    for year, g in x.groupby("season"):
        table = weekly(g)
        blocks.append(table)
        draws = rng.integers(22, size=(10000, 22))
        ref = m3o.resample(m3q.m3p.neutral_blocks(g), draws)
        original = m3o.m3n.resample(m3o.m3n.block_sums(g), draws)
        for mix, values in resample(table, draws).items():
            mag, align, excess = values.T
            m3o.match(mag-align, excess)
            m3o.match(excess, ref[mix][:, 0]-.25)
            m3o.match(4*mag-2*align, original[mix][:, 0]-.25)
            sel = previous[0].query("season == @year and mix == @mix and metric == 'brier' and reference == 'constant'")
            old = previous[1].query("season == @year and mix == @mix and reference == 'constant'")
            m3o.match(excess[10001:], old.brier)
            m3o.match(np.r_[excess[0], np.quantile(excess[1:10001], [.025, .975])],
                      sel[["delta", "lo", "hi"]].to_numpy().ravel())
            for term, v in zip(TERMS, values.T, strict=True):
                lo, hi = np.quantile(v[1:10001], [.025, .975])
                d = v[10001:]
                stats.append(dict(season=year, mix=mix, term=term, estimate=v[0], lo=lo, hi=hi,
                                  positive=(d > 0).sum(), omit_min=d.min(), omit_max=d.max()))
            omissions.append(pd.DataFrame(values[10001:], columns=TERMS).assign(
                season=year, mix=mix, week_start=sorted(g.week.unique())))
    return pd.DataFrame(stats), pd.concat(blocks, ignore_index=True), pd.concat(omissions, ignore_index=True)
