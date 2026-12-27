"""M3y. Paired season changes after removing unknown rating result dates."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_brier_change as m3x
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import require

PINS = {
    "effects": "9a2b3e10ae4e5b25fccff1e058d8701a45749a76aa88d1ca175869464364ada5",
    "omissions": "0ab04893dfb32f9fad4651459ca4282c298bf720fd5b9908bb46caa5e6c2f71a",
}


def support(x):
    rows = []
    for year, g in x.groupby("season"):
        kept = g[~g.missing_max]
        require(set(g.week) == set(kept.week) and g.week.nunique() == 22, "changed week grid")
        for label, z in [("full", g), ("known", kept), ("excluded", g[g.missing_max])]:
            rows.append(dict(season=year, sample=label, games=len(z), covers=int(z.y.sum()),
                             first=z.game_date.min(), last=z.game_date.max(), dates=z.game_date.nunique(),
                             weeks=z.week.nunique(), cells=z.groupby(["week", "equal"]).ngroups,
                             equal=int(z.equal.sum()), unequal=int((~z.equal).sum()), books=z.book.nunique(),
                             min_lead=z.lead.min(), median_lead=z.lead.median(), max_lead=z.lead.max()))
    return pd.DataFrame(rows)


def contrast(a, b):
    require(a.shape == b.shape == (10023, 6), "unpaired seasonal levels")
    v = np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])
    match(v[:, :-1].sum(axis=1), v[:, -1])
    return v


def analyze(x, base, repo=Path(".")):
    prior = m3x.analyze(x, base, repo)
    for (name, digest), frame in zip(PINS.items(), prior, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-26-ncaabb-06-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3x "+name)
    require(len(x) == 10233 and x.missing_max.notna().all() and x.missing_max.sum() == 226,
            "rating date support")
    coverage = support(x)
    rng = np.random.default_rng(27052025)
    annual = {}
    for year, g in x.groupby("season"):
        draws = rng.integers(22, size=(10000, 22))
        annual[year] = (m3x.levels(g, draws), m3x.levels(g[~g.missing_max], draws))
    stats, omissions = [], []
    for key in annual[2022][0]:
        mix, forecast = key
        full, known = [(a[key], b[key]) for a, b in zip(annual[2022], annual[2023], strict=True)]
        ref, test = contrast(*full), contrast(*known)
        paired = test-ref
        match(paired, contrast(known[0]-full[0], known[1]-full[1]))
        selector = "mix == @mix and forecast == @forecast"
        old = prior[0].query(selector).set_index("term").loc[m3x.TERMS]
        deleted = prior[1].query(selector)
        match(ref[0], old.change)
        match(ref[10001:], deleted[m3x.TERMS].to_numpy())
        for k, term in enumerate(m3x.TERMS):
            lo, hi = np.quantile(test[1:10001, k], [.025, .975])
            pl, ph = np.quantile(paired[1:10001, k], [.025, .975])
            d = test[10001:, k]
            stats.append(dict(mix=mix, forecast=forecast, term=term, full_change=ref[0,k],
                              known_2022=known[0][0,k], known_2023=known[1][0,k], change=test[0,k],
                              lo=lo, hi=hi, positive=(d > 0).sum(), omit_min=d.min(), omit_max=d.max(),
                              filter_effect=paired[0,k], filter_lo=pl, filter_hi=ph))
        out = deleted[["omitted_season", "omitted_week", "mix", "forecast"]].copy()
        out[m3x.TERMS] = test[10001:]
        out[["filter_"+term for term in m3x.TERMS]] = paired[10001:]
        omissions.append(out)
    return pd.DataFrame(stats), pd.concat(omissions, ignore_index=True), coverage
