"""M3g. Pair-weighted ranking of forecast gaps against actual covers within weeks."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_week_binary as m3f
from scripts.research.ncaabb.spread_week_binary import KEYS, STRATA, require, verified
from scripts.research.ncaabb.spread_price_mix import WEIGHTS


def counts(z, key):
    """All opposite-outcome pairs from one week and price group."""
    gap = (z[key]-z.market).to_numpy()
    require(np.isfinite(gap).all() and z.y.isin([0, 1]).all(), "invalid pair input")
    cover = z.y.eq(1).to_numpy()
    high, low = gap[cover], np.sort(gap[~cover])
    left = np.searchsorted(low, high, side="left")
    right = np.searchsorted(low, high, side="right")
    n = len(high)*len(low)
    return n, int(left.sum()), int((right-left).sum()), 0 if n else len(z)


def season_auc(g, rng, reference, support):
    weeks = sorted(g.week.unique())
    require(len(weeks) == 22, "week count")
    draws = rng.integers(22, size=(10000, 22))
    strata = []
    for equal, label in zip((True, False), STRATA[:2], strict=True):
        z = g[g.equal == equal]
        ref = reference.loc[(g.season.iloc[0], equal)]
        forecasts = []
        for key in KEYS:
            weekly = np.array([counts(z[z.week == w], key) for w in weeks])
            total = weekly.sum(axis=0)
            n, wins, ties, without = total
            require(n == ref.opposite_outcomes and len(z) == ref.games, "M3e support")
            support.append(dict(season=g.season.iloc[0], prices=label, forecast=key,
                                games=len(z), unpairable=without, paired_weeks=(weekly[:, 0]>0).sum(),
                                pairs=n, wins=wins, ties=ties, losses=n-wins-ties))
            # Repeated weeks contribute repeated counts, with no cross-copy pairs.
            sums = np.vstack([total, weekly[draws].sum(axis=1), total-weekly])
            den, win, tie, _ = sums.T
            forecasts.append(np.divide(win+0.5*tie, den, out=np.full(len(den), np.nan), where=den>0))
        strata.append(np.stack(forecasts, axis=1))
    strata.append(WEIGHTS[0]*strata[0]+WEIGHTS[1]*strata[1])
    return weeks, np.stack(strata, axis=1)


def analyze(x, base, repo=Path(".")):
    for name, frame, digest in zip(
        ("binary", "omissions"), m3f.analyze(x, base, repo),
        ("2f11aa5a343f87fd364e0098292ac6654a9dd70b9a46cf7ddeec2588b0efc903",
         "7d6bcce025fa638e6d2fdbc24a3661c5d0e5d7650f0daf17d5cc35499ddfb9cc"),
        strict=True,
    ):
        path = repo/f"docs/research/implementations/2026-12-21-ncaabb-05-{name}.csv"
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest and
                frame.to_csv(index=False).encode() == path.read_bytes(), "M3f "+name)
    reference = m3f.m3e.pair_audit(x).set_index(["season", "equal"])
    rng = np.random.default_rng(27052025)
    calendar, samples, support = [], {}, []
    for season, g in x.groupby("season"):
        weeks, samples[season] = season_auc(g, rng, reference, support)
        calendar.extend((season, w.date().isoformat()) for w in weeks)
    a, b = samples[2022], samples[2023]
    delta, omitted = m3f.changes(a, b)
    deletions = pd.DataFrame(calendar, columns=["season", "week_start"])
    rows = []
    for s, label in enumerate(STRATA):
        for k, key in enumerate(KEYS):
            row = dict(prices=label, forecast=key)
            for field, values in (("auc_2022", a), ("auc_2023", b), ("change", delta)):
                v = values[:10001, s, k]
                row[field] = v[0]
                row[field+"_draws"] = np.isfinite(v[1:]).sum()
                row[field+"_lo"], row[field+"_hi"] = (
                    np.quantile(v[1:], [.025, .975]) if np.isfinite(v).all() else (np.nan, np.nan))
            v = omitted[:, s, k]
            row.update(omit_min=v.min(), omit_max=v.max(), valid_omissions=np.isfinite(v).sum(),
                       negative_omissions=(v < 0).sum())
            rows.append(row)
            if label == "fixed":
                deletions[key] = v
    return pd.DataFrame(rows), pd.DataFrame(support), deletions
