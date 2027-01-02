"""M3u. Split the change in twice the forecast-cover covariance by calendar week."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_alignment as m3s
from scripts.research.ncaabb import spread_alignment_change as m3t
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import WEIGHTS, require

PINS = {
    "effects": "5c8760736db8675b914bc45b4db38e265358d7a4b0b3683f774ef07b090e8965",
    "omissions": "a17c625b8bfb0c63b51a4ebeb1725142fb417c77532c1c2b4ddaeb8edc1db498",
}
TERMS = ["within_week", "between_weeks", "covariance_term"]


def split(table, draws):
    """Weight individual games first. Repeated weeks receive their full multiplicity."""
    require(draws.shape == (10000, 22) and ((draws >= 0) & (draws < 22)).all(), "week draws")
    cells = table[["games", "forecast", "covers", "covered_forecast"]].to_numpy().reshape(22, 2, 4)
    counts = np.vstack([np.ones(22), [np.bincount(r, minlength=22) for r in draws], 1-np.eye(22)])
    n = counts @ cells[:, :, 0]
    require((n > 0).all(), "empty price group")
    factors = dict(observed=np.ones_like(n)/n.sum(axis=1, keepdims=True), fixed=WEIGHTS/n)
    result = {}
    for mix, factor in factors.items():
        moments = np.einsum("dg,wgk->dwk", factor, cells)*counts[:, :, None]
        mass, p, y, py = moments.transpose(2, 0, 1)
        match(mass.sum(axis=1), 1)
        # Product of weekly means weighted by week mass. Absent weeks contribute zero.
        mid = np.divide(p*y, mass, where=mass > 0, out=np.zeros_like(mass)).sum(axis=1)
        within = 2*(py.sum(axis=1)-mid)
        between = 2*(mid-p.sum(axis=1)*y.sum(axis=1))
        result[mix] = np.column_stack([within, between, within+between])
    return result


def analyze(x, base, repo=Path(".")):
    prior = m3t.analyze(x, base, repo)
    for (name, digest), frame in zip(PINS.items(), prior, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-26-ncaabb-02-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3t "+name)
    rng = np.random.default_rng(27052025)
    samples, refs = {}, {}
    for year, g in x.groupby("season"):
        table = m3s.weekly(g)
        draws = rng.integers(22, size=(10000, 22))
        samples[year], refs[year] = split(table, draws), m3s.resample(table, draws)
        for mix, values in samples[year].items():
            match(values[:, 2], refs[year][mix][:, 4])
    stats, omissions = [], []
    for mix in ("observed", "fixed"):
        before, after = samples[2022][mix], samples[2023][mix]
        change = np.vstack([after[:10001]-before[:10001],
                            after[0]-before[10001:], after[10001:]-before[0]])
        match(change[:, 2], m3t.contrasts(refs[2022][mix], refs[2023][mix])[:, 4])
        match(change[:, 0]+change[:, 1], change[:, 2])
        old = prior[1].query("mix == @mix")
        match(change[10001:, 2], old.covariance_term)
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
