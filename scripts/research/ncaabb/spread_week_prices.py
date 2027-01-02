"""M3v. Decompose M3u within-week forecast association by spread price group."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_alignment as m3s
from scripts.research.ncaabb import spread_week_covariance as m3u
from scripts.research.ncaabb.spread_price_mix import WEIGHTS, require
from scripts.research.ncaabb.spread_market_midpoint import match

PINS = {
    "effects": "cc24465074dea292d43192bdeb4393255c98614b8c39f316f3bf78e3e5792c20",
    "omissions": "fadf50d9b318ce20a683f615b56faf0769b9b9145ae2ce6adabfe5290fd6ffe2",
}
TERMS = ["equal_contribution", "unequal_contribution", "within_groups",
         "between_groups", "within_week", "equal_rate", "unequal_rate"]


def split(table, draws):
    """Rates use group denominators. Contributions use the full sample denominator."""
    require(table.prices.tolist() == ["equal", "unequal"]*22, "price order")
    ref = m3u.split(table, draws)
    n, p, y, py = table[["games", "forecast", "covers", "covered_forecast"]].to_numpy(
        dtype=float).reshape(22, 2, 4).transpose(2, 0, 1)
    pbar = np.divide(p, n, out=np.zeros_like(p), where=n > 0)
    ybar = np.divide(y, n, out=np.zeros_like(y), where=n > 0)
    cross = 2*(py-pbar*y)
    counts = np.vstack([np.ones(22), [np.bincount(d, minlength=22) for d in draws], 1-np.eye(22)])
    sizes = counts @ n
    rates = (counts @ cross)/sizes
    result = {}
    for mix, weights in [("observed", sizes/sizes.sum(axis=1, keepdims=True)),
                         ("fixed", np.broadcast_to(WEIGHTS, sizes.shape))]:
        parts = rates*weights
        within = parts.sum(axis=1)
        # Each absent group contributes zero mass. Calculate between-group
        # covariance directly from the two mean gaps, before repeating weeks.
        a, b = (weights[:, :, None]/sizes[:, :, None]*n.T).transpose(1, 0, 2)
        gaps = (pbar[:, 0]-pbar[:, 1])*(ybar[:, 0]-ybar[:, 1])
        between = (2*counts*a*b/(a+b)) @ gaps
        match(within+between, ref[mix][:, 0])
        result[mix] = np.column_stack([parts, within, between, within+between, rates])
    return result


def analyze(x, base, repo=Path(".")):
    prior = m3u.analyze(x, base, repo)
    for (name, digest), frame in zip(PINS.items(), prior, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-26-ncaabb-03-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3u "+name)
    rng = np.random.default_rng(27052025)
    samples = {year: split(m3s.weekly(g), rng.integers(22, size=(10000, 22)))
               for year, g in x.groupby("season")}
    stats, omissions = [], []
    for mix in ("observed", "fixed"):
        before, after = samples[2022][mix], samples[2023][mix]
        change = np.vstack([after[:10001]-before[:10001],
                            after[0]-before[10001:], after[10001:]-before[0]])
        match(change[:, 0]+change[:, 1], change[:, 2])
        match(change[:, 2]+change[:, 3], change[:, 4])
        old = prior[1].query("mix == @mix")
        match(change[10001:, 4], old.within_week)
        omitted = old[["omitted_season", "omitted_week", "mix"]].copy()
        omitted[TERMS] = change[10001:]
        omissions.append(omitted)
        for k, term in enumerate(TERMS):
            row = dict(mix=mix, term=term)
            for label, v in [("season_2022", before[:, k]), ("season_2023", after[:, k]),
                             ("change", change[:, k])]:
                row[label] = v[0]
                row[label+"_lo"], row[label+"_hi"] = np.quantile(v[1:10001], [.025, .975])
            d = change[10001:, k]
            stats.append(dict(**row, negative=(d < 0).sum(), omit_min=d.min(), omit_max=d.max()))
    return pd.DataFrame(stats), pd.concat(omissions, ignore_index=True)
