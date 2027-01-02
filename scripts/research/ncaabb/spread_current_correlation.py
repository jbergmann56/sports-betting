"""M4f. Standardize pooled within-week and price covariance for current SRS."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_current_covariance as m4e
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import require, WEIGHTS

PINS = {
    "effects": "cd70792e37c4a1a2a3220fa5ba3d8224f1d86a27ee3c0690c8682340c0264606",
    "omissions": "9acd5f220140108a857c40ffa28db0a01965ebe7c59a675bd59c2722e60a2d70",
    "weekly": "ed18df6acb7f0d6f7048c07f7809498c617983c06246d1fb1e16970a8b6f1049",
}
TERMS = ["correlation", "forecast_sd", "outcome_sd", "covariance"]


def standardize(moments):
    cross, vp, vy = moments.T
    require(np.isfinite(moments).all() and (vp > 0).all() and (vy > 0).all(),
            "undefined within-group correlation")
    sp, sy = np.sqrt(vp), np.sqrt(vy)
    r = cross/(sp*sy)
    require((abs(r) <= 1+1e-12).all(), "correlation out of bounds")
    return np.column_stack([r, sp, sy, cross])


def sample(t, draws):
    ref, cells = m4e.split(t, draws)
    n, p, y, pp, yy, py = t[["games", "p", "y", "pp", "yy", "py"]].to_numpy().T

    def center(raw, product):
        return raw-np.divide(product, n, out=np.zeros_like(n, dtype=float), where=n > 0)

    cross, vp, vy = center(py, p*y), center(pp, p*p), center(yy, y*y)
    match(-2*cross, cells.within_sum)
    match(np.column_stack([cross, vp, vy])[n <= 1], 0)
    cells = cells[["season", "week", "equal", "games"]].assign(cross=cross, pp=vp, yy=vy)
    data = np.column_stack([n, cross, vp, vy]).reshape(21, 2, 4)
    total = data.sum(axis=0)
    rows = np.concatenate([total[None], data[draws].sum(axis=1), total-data])
    counts, sums = rows[:, :, :1], rows[:, :, 1:]
    require((counts > 0).all(), "unsupported prices")
    # Average centered moments before dividing by SDs. Cells can be singletons.
    result = dict(observed=standardize(sums.sum(axis=1)/counts.sum(axis=1)),
                  fixed=standardize(((sums/counts)*WEIGHTS[None, :, None]).sum(axis=1)))
    for mix, values in result.items():
        match(-2*values[:, 0]*values[:, 1]*values[:, 2], ref[mix][:, 1])
    return result, cells


def analyze(repo=Path(".")):
    root = repo/"docs/research/implementations"
    prior = m4e.analyze(repo)
    for (key, pin), frame in zip(PINS.items(), prior, strict=True):
        recorded = (root/f"2026-12-27-ncaabb-05-{key}.csv").read_bytes()
        require(sha256(recorded).hexdigest() == pin
                and frame.to_csv(index=False).encode() == recorded, "M4e "+key)
    path = root/"2026-12-27-ncaabb-04-weekly.csv"
    require(sha256(path.read_bytes()).hexdigest() == m4e.PINS["weekly"], "M4d weekly sums")
    table = pd.read_csv(path, float_precision="round_trip")
    rng = np.random.default_rng(27052025)
    annual, blocks = {}, []
    for year, t in table.groupby("season"):
        annual[year], cells = sample(t, rng.integers(21, size=(10000, 21)))
        blocks.append(cells)
    effects, omissions = [], []
    for mix, a in annual[2022].items():
        b = annual[2023][mix]
        delta = np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])
        previous = prior[1].query("mix == @mix")
        out = previous[["omitted_season", "omitted_week", "games_removed", "mix"]].copy()
        out[TERMS] = delta[10001:]
        match(-2*out.covariance, previous.within)
        active = out.games_removed.gt(0)
        require(active.sum() == 28 and len(out) == 42, "omission coverage")
        match(out.loc[~active, TERMS].to_numpy(), delta[0])
        omissions.append(out)
        for k, term in enumerate(TERMS):
            row = dict(mix=mix, term=term)
            for name, vals in [("s2022", a), ("s2023", b), ("change", delta)]:
                row[name] = vals[0, k]
                row[name+"_lo"], row[name+"_hi"] = np.quantile(vals[1:10001, k], [.025, .975])
            v = out[term]
            effects.append(dict(**row, negative=v.lt(0).sum(), active_negative=v[active].lt(0).sum(),
                                omit_min=v.min(), omit_max=v.max()))
    return pd.DataFrame(effects), pd.concat(omissions, ignore_index=True), pd.concat(blocks, ignore_index=True)
