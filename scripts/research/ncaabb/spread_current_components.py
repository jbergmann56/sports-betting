"""M4d. Pooled Brier decomposition within the archived current-SRS phase."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_rating_phase as ph
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import WEIGHTS, require

PINS = {
    "effects": "2cf930c19d02bd114d906a256517c6cd7ea15fe7825d6d3e6a0e6e47cc3ee7de",
    "omissions": "cc185d61d8271ea7f35282b7892a6ae464caac88e3164420136f19c4613d7d4a",
    "weekly": "d177d1779973e6509448416f6b62690a1895dce08819ff38e7ba6ce502dd78bb",
    "coverage": "9738018f6432c32a3abe7f705dcb8b1be672a996d491ab25c3107c7ddb3704e8",
}
SUMS = ["games", "p", "y", "pp", "yy", "py", "brier"]
TERMS = ["brier", "bias_squared", "forecast_variance", "outcome_variance",
         "negative_twice_covariance", "without_mean_bias", "bias"]


def components(m):
    p, y, pp, yy, py, loss = m.T
    bias = p-y
    vp, vy = pp-p*p, yy-y*y
    association = -2*(py-p*y)
    require(np.isfinite(m).all() and (vp >= -1e-12).all() and (vy >= -1e-12).all(),
            "invalid pooled moments")
    match(yy, y)
    centered = vp+vy+association
    match(centered, loss-bias**2)
    return np.column_stack([loss, bias**2, vp, vy, association, centered, bias])


def sample(table, draws):
    require(table.equal.tolist() == [True, False]*21 and table.week.nunique() == 21
            and not table.duplicated(["week", "equal"]).any(), "week and price grid")
    data = table[SUMS].to_numpy().reshape(21, 2, len(SUMS))
    total = data.sum(axis=0)
    sums = np.concatenate([total[None], data[draws].sum(axis=1), total-data])
    n, raw = sums[:, :, :1], sums[:, :, 1:]
    require((n > 0).all(), "unsupported price stratum")
    # Pool first so the fixed mix includes variation between price strata.
    return dict(observed=components(raw.sum(axis=1)/n.sum(axis=1)),
                fixed=components(((raw/n)*WEIGHTS[None, :, None]).sum(axis=1)))


def analyze(package, x, repo=Path(".")):
    prev = ph.analyze(package, x, repo)
    for (key, pin), frame in zip(PINS.items(), prev, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-27-ncaabb-03-{key}.csv").read_bytes()
        require(sha256(data).hexdigest() == pin and data == frame.to_csv(index=False).encode(), key)
    rng = np.random.default_rng(27052025)
    annual, tables, removed = {}, [], []
    for year, g in ph.cohort(package, x).groupby("season"):
        ref = prev[2].query("season == @year and population == 'all'")
        u = g[g.phase == "current"]
        require(len(u) == {2022: 2829, 2023: 2972}[year] and u.week.nunique() == 14,
                "current phase coverage")
        p, y = u.v4, u.y.astype(float)
        keys = ["week", "equal"]
        grid = ref[ref.phase == "current"][keys].reset_index(drop=True)
        summed = u.assign(p=p, y=y, pp=p*p, yy=y*y, py=p*y).groupby(keys)[SUMS].sum()
        t = grid.join(summed, on=keys).fillna(0)
        match(t[["games", "brier"]], ref[ref.phase == "current"][["games", "brier"]])
        draws = rng.integers(21, size=(10000, 21))
        annual[year] = sample(t, draws)
        old = ph.sample(ref, draws, None)
        for mix, vals in annual[year].items():
            match(vals[:, 0], old[mix][:, 1])
        tables.append(t.assign(season=year))
        removed.extend((year, wk, int(n)) for wk, n in t.groupby("week").games.sum().items())
    effects, omissions = [], []
    for mix, a in annual[2022].items():
        b = annual[2023][mix]
        delta = np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])
        match(delta[:, 0], delta[:, 1:5].sum(axis=1))
        out = pd.DataFrame(removed, columns=["omitted_season", "omitted_week", "games_removed"])
        out[TERMS] = delta[10001:]
        old = prev[1].query("population == 'all' and mix == @mix")
        match(out.brier, old.current)
        require(out.games_removed.gt(0).sum() == 28, "active weeks")
        omissions.append(out.assign(mix=mix))
        for j, term in enumerate(TERMS):
            row = dict(mix=mix, term=term)
            for label, vals in [("s2022", a), ("s2023", b), ("change", delta)]:
                row[label] = vals[0, j]
                row[label+"_lo"], row[label+"_hi"] = np.quantile(vals[1:10001, j], [.025, .975])
            v = out[term]
            effects.append(dict(**row, positive=v.gt(0).sum(),
                                active_positive=(v.gt(0) & out.games_removed.gt(0)).sum(),
                                omit_min=v.min(), omit_max=v.max()))
    return pd.DataFrame(effects), pd.concat(omissions, ignore_index=True), pd.concat(tables, ignore_index=True)
