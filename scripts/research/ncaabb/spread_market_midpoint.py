"""M3o. Fixed halfway shrinkage of V4 spread probabilities toward the no-vig market."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_paired_loss as m3n
from scripts.research.ncaabb.spread_price_mix import METRICS, WEIGHTS, losses, require

PINS = {
    "effects": "1107603373b6ecf2b227030526a51d5ddb8a6c4a1b1bc70b6ac49ffc0c4f25bb",
    "weekly": "acc84f7bb4d72729e425a78e73fc8f571b61763ed3bf7ad1169aba5652e27d56",
    "omissions": "5c404b6b103581344b849892ceadf5eb59f1d97bff67862fda530483429ace11",
}


def match(a, b):
    require(np.allclose(a, b, atol=1e-12, rtol=0), "midpoint reconciliation")


def midpoint_blocks(g):
    z = g.assign(midpoint=(g.v4+g.market)/2)
    score = losses(z, "midpoint")
    score["squared_gap"] = (z.v4-z.market)**2
    match(score.brier, (losses(z, "v4").brier+losses(z, "market").brier)/2-score.squared_gap/4)
    score["games"] = 1
    score["prices"] = np.where(z.equal, "equal", "unequal")
    grid = pd.MultiIndex.from_product([sorted(g.week.unique()), ["equal", "unequal"]],
                                      names=["week_start", "prices"])
    table = score.groupby([z.week, "prices"]).sum().reindex(grid, fill_value=0)
    return table.reset_index().assign(season=g.season.iloc[0])


def resample(table, draws):
    values = table[["games", "brier", "logloss", "squared_gap"]].to_numpy().reshape(-1, 2, 4)
    total = values.sum(axis=0)
    blocks = np.concatenate([total[None], values[draws].sum(axis=1), total-values])
    n = blocks[:, :, :1]
    require((n > 0).all(), "no games in price group")
    means = blocks[:, :, 1:]/n
    return dict(observed=blocks[:, :, 1:].sum(axis=1)/n.sum(axis=1),
                fixed=means[:, 0]*WEIGHTS[0]+means[:, 1]*WEIGHTS[1],
                equal=means[:, 0], unequal=means[:, 1])


def analyze(x, base, repo=Path(".")):
    anchors = m3n.analyze(x, base, repo)
    for (name, digest), frame in zip(PINS.items(), anchors, strict=True):
        path = repo/f"docs/research/implementations/2026-12-22-ncaabb-04-{name}.csv"
        data = path.read_bytes()
        require(sha256(data).hexdigest() == digest and data == frame.to_csv(index=False).encode(),
                "M3n "+name)
    rng = np.random.default_rng(27052025)
    stats, weekly, omissions = [], [], []
    for year, g in x.groupby("season"):
        dates = sorted(g.week.unique())
        draws = rng.integers(22, size=(10000, 22))
        table = midpoint_blocks(g)
        old = anchors[1][anchors[1].season == year]
        keys = ["week_start", "prices"]
        require(table.set_index(keys).games.equals(old.set_index(keys).games.sort_index()), "calendar")
        weekly.append(table)
        refs = m3n.resample(old, draws)
        for mix, vals in resample(table, draws).items():
            match(vals[:, 0], (refs[mix][:, 0]+refs[mix][:, 4])/2-vals[:, 2]/4)
            for comp, offset in (("v4", 0), ("market", 4)):
                ref = refs[mix][:, offset:offset+2]
                delta = vals[:, :2]-ref
                for k, metric in enumerate(METRICS):
                    v = delta[:, k]
                    lo, hi = np.quantile(v[1:10001], [.025, .975])
                    d = v[10001:]
                    stats.append(dict(season=year, mix=mix, comparator=comp, metric=metric,
                                      midpoint=vals[0, k], reference=ref[0, k], delta=v[0],
                                      lo=lo, hi=hi, negative=(d < 0).sum(), omit_min=d.min(),
                                      omit_max=d.max(), mean_squared_gap=vals[0, 2]))
                omissions.append(pd.DataFrame(dict(season=year, mix=mix, comparator=comp,
                                                   week_start=dates, brier=delta[10001:, 0],
                                                   logloss=delta[10001:, 1])))
    return pd.DataFrame(stats), pd.concat(weekly, ignore_index=True), pd.concat(omissions, ignore_index=True)
