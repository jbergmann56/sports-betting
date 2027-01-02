"""M3t. Direct 2023 minus 2022 contrasts of the M3s spread alignment terms."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_alignment as m3s
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import require

PINS = {
    "effects": "5496df2f8fcb61cc7291feb090248391c5ce3eb05f5c0aef432d68db3dbcb507",
    "weekly": "882b2be01c9c715c6ba9684f971a193b59c044ba53dc0c0d37f2b25e0174310d",
    "omissions": "b17e6c01ecb27796fcf7b734f3df118faa72e7d63cad10f998f20a41081308f1",
}


def contrasts(before, after):
    """Point and independent season draws, then omit one week in just one season."""
    require(before.shape == after.shape == (10023, 6), "expected point, draws, omissions")
    change = np.vstack([after[:10001]-before[:10001],
                        after[0]-before[10001:], after[10001:]-before[0]])
    match(change[:, 0]-change[:, 1], change[:, 2])
    match(change[:, 3]+change[:, 4], change[:, 5])
    return change


def analyze(x, base, repo=Path(".")):
    prior = m3s.analyze(x, base, repo)
    for (name, digest), frame in zip(PINS.items(), prior, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-26-ncaabb-01-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3s "+name)
    rng = np.random.default_rng(27052025)
    samples, dates = {}, []
    for season, table in prior[1].groupby("season"):
        weeks = sorted(table.week_start.unique())
        require(len(weeks) == 22, "week support")
        dates.extend((season, w) for w in weeks)
        draws = rng.integers(22, size=(10000, 22))
        samples[season] = m3s.resample(table, draws)
    require(sorted(samples) == [2022, 2023], "season labels")
    stats, omissions = [], []
    for mix in ("observed", "fixed"):
        before, after = samples[2022][mix], samples[2023][mix]
        change = contrasts(before, after)
        for year, values in [(2022, before), (2023, after)]:
            old = prior[0].query("season == @year and mix == @mix").set_index("term")
            match(values[0], old.loc[m3s.TERMS, "estimate"])
            deleted = prior[2].query("season == @year and mix == @mix")
            match(values[10001:], deleted[m3s.TERMS].to_numpy())
        for k, term in enumerate(m3s.TERMS):
            v = change[:, k]
            lo, hi = np.quantile(v[1:10001], [.025, .975])
            d = v[10001:]
            stats.append(dict(mix=mix, term=term, season_2022=before[0,k], season_2023=after[0,k],
                              change=v[0], lo=lo, hi=hi, negative=(d < 0).sum(),
                              omit_min=d.min(), omit_max=d.max()))
        omitted = pd.DataFrame(dates, columns=["omitted_season", "omitted_week"])
        omitted[m3s.TERMS] = change[10001:]
        omissions.append(omitted.assign(mix=mix))
    return pd.DataFrame(stats), pd.concat(omissions, ignore_index=True)
