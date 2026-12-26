"""M3x. Signed contributions to historical spread Brier changes for two forecasts."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_alignment as m3s
from scripts.research.ncaabb import spread_brier_components as m3r
from scripts.research.ncaabb import spread_price_change as m3w
from scripts.research.ncaabb import spread_week_covariance as m3u
from scripts.research.ncaabb import spread_week_prices as m3v
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import WEIGHTS, require

PINS = {
    "effects": "7c03d01c6286727c7e12be5e3cdce63b8064a2e62884e3e9ad3ad6b85f3ed325",
    "omissions": "be1f8932efd43f01c83cf7d1e629420c85b41c6f7a93117f2904023b9fa26351",
}
TERMS = ["magnitude", "mean_product", "between_weeks", "between_prices_in_week",
         "within_week_price", "brier"]


def direct(g, draws):
    """Compute both losses on raw games, independent of component scaling."""
    week = pd.factorize(g.week, sort=True)[0]
    group = 2*week+(~g.equal).to_numpy(dtype=int)
    y, p = g.y.to_numpy(), g.v4.to_numpy()
    require(len(np.unique(week)) == 22 and np.isin(y, [0, 1]).all(), "cohort")
    raw = (np.ones(len(y)), ((p+.5)/2-y)**2, (p-y)**2)
    cells = np.stack([np.bincount(group, weights=v, minlength=44) for v in raw],
                     axis=1).reshape(22, 2, 3)
    full = cells.sum(axis=0)
    sums = np.concatenate([full[None], cells[draws].sum(axis=1), full-cells])
    n, losses = sums[:, :, :1], sums[:, :, 1:]
    require((n > 0).all(), "empty price group")
    return dict(observed=losses.sum(axis=1)/n.sum(axis=1),
                fixed=((losses/n)*WEIGHTS[None, :, None]).sum(axis=1))


def levels(g, draws):
    table = m3s.weekly(g)
    costs = m3r.resample(m3r.weekly(g), draws)
    means = m3s.resample(table, draws)
    weeks = m3u.split(table, draws)
    prices = m3v.split(table, draws)
    result = {}
    for mix, scores in direct(g, draws).items():
        alignment = np.column_stack([means[mix][:, 3], weeks[mix][:, 1],
                                     prices[mix][:, 3], prices[mix][:, 2]])
        match(alignment.sum(axis=1), costs[mix][:, 1])
        for j, name in enumerate(("midpoint", "v4")):
            scale = j+1
            parts = np.column_stack([scale**2*costs[mix][:, 0], -scale*alignment])
            match(.25+parts.sum(axis=1), scores[:, j])
            result[mix, name] = np.column_stack([parts, scores[:, j]])
    return result


def analyze(x, base, repo=Path(".")):
    prior = m3w.analyze(x, base, repo)
    for (name, digest), frame in zip(PINS.items(), prior, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-26-ncaabb-05-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3w "+name)
    rng = np.random.default_rng(27052025)
    annual = {year: levels(g, rng.integers(22, size=(10000, 22)))
              for year, g in x.groupby("season")}
    stats, omissions = [], []
    for (mix, forecast), a in annual[2022].items():
        b = annual[2023][mix, forecast]
        delta = np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])
        match(delta[:, :-1].sum(axis=1), delta[:, -1])
        if mix == "observed":
            factor = -1 if forecast == "midpoint" else -2
            old = prior[0].set_index("term").loc["combined_contribution", "change"]
            match(delta[0, 4], factor*old)
            match(delta[10001:, 4], factor*prior[1].combined_contribution)
        for k, term in enumerate(TERMS):
            v = delta[:, k]
            lo, hi = np.quantile(v[1:10001], [.025, .975])
            d = v[10001:]
            stats.append(dict(mix=mix, forecast=forecast, term=term, season_2022=a[0,k],
                              season_2023=b[0,k], change=v[0], lo=lo, hi=hi,
                              positive=(d > 0).sum(), omit_min=d.min(), omit_max=d.max()))
        deleted = prior[1][["omitted_season", "omitted_week"]].copy()
        deleted[TERMS] = delta[10001:]
        omissions.append(deleted.assign(mix=mix, forecast=forecast))
    return pd.DataFrame(stats), pd.concat(omissions, ignore_index=True)
