"""M3n. Direct game-level V4 minus broader loss on all matched spread decisions."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_price_mix as m3a
from scripts.research.ncaabb.spread_price_mix import METRICS, WEIGHTS, losses, require

MODELS = ("v4", "broader", "market")


def block_sums(g):
    """Retain every calendar week, including absent price cells."""
    weeks = sorted(g.week.unique())
    require(len(weeks) == 22 and g.y.isin([0, 1]).all(), "weekly cohort")
    tables = []
    for equal, name in ((True, "equal"), (False, "unequal")):
        z = g[g.equal == equal]
        scores = pd.concat([losses(z, k).add_prefix(k+"_") for k in MODELS], axis=1)
        scores["games"] = 1
        scores["changed"] = (z.v4-z.broader).abs().gt(1e-12).astype(int)
        scores["covers"] = z.y.astype(int)
        w = scores.groupby(z.week).sum().reindex(weeks, fill_value=0)
        w.index.name = "week_start"
        tables.append(w.reset_index().assign(prices=name, season=g.season.iloc[0]))
    return pd.concat(tables, ignore_index=True)


def resample(blocks, draws):
    """Sum games and losses on shared week draws, then normalize by mix."""
    cols = ["games"]+[k+"_"+metric for k in MODELS for metric in METRICS]
    data = np.stack([blocks.loc[blocks.prices.eq(label), cols].to_numpy(float)
                     for label in ("equal", "unequal")], axis=1)
    total = data.sum(axis=0)
    agg = np.concatenate([total[None], data[draws].sum(axis=1), total-data])
    sizes = agg[:, :, :1]
    require((sizes > 0).all(), "unsupported price group")
    means = agg[:, :, 1:]/sizes
    observed = agg[:, :, 1:].sum(axis=1)/sizes.sum(axis=1)
    fixed = (means*WEIGHTS[None, :, None]).sum(axis=1)
    return {"observed": observed, "fixed": fixed,
            "equal": means[:, 0], "unequal": means[:, 1]}


def analyze(x, base, repo=Path(".")):
    folder = repo/"docs/research/implementations"
    for path, digest, actual in (
        ("2026-12-20-ncaabb-22-market.csv",
         "97bd0822af7294d5b3976ba706604f460df6bcee5af6180183bae86ec040ee25", base),
        ("2026-12-21-ncaabb-00-mix.csv",
         "0f7a517e796de5637444de9310b34b95ca6e0f632efeeec757147034fd215985", m3a.analyze(x, base, repo)),
    ):
        evidence = (folder/path).read_bytes()
        require(sha256(evidence).hexdigest() == digest and
                actual.to_csv(index=False).encode() == evidence, path)
    rng, audit_rng = (np.random.default_rng(27052025) for _ in range(2))
    summary, weekly, omitted = [], [], []
    for year, g in x.groupby("season"):
        blocks = block_sums(g)
        weekly.append(blocks)
        weeks = sorted(g.week.unique())
        require(blocks.games.sum() == len(g), "all decisions")
        samples = resample(blocks, rng.integers(22, size=(10000, 22)))
        raw, common, groups = m3a.weekly(g, audit_rng)
        refs = dict(observed=raw, fixed=common, equal=groups[:, 0], unequal=groups[:, 1])
        for mix, values in samples.items():
            diff = values[:, :2]-values[:, 2:4]
            reference = refs[mix]
            require(np.allclose(diff[:10001], reference[:, :2]-reference[:, 2:4],
                                atol=1e-12, rtol=0), "M3a paired draws")
            if mix == "observed":
                for j, key in enumerate(MODELS):
                    row = base[base["sample"].eq(year) & base.forecast.eq(key)].iloc[0]
                    require(np.allclose(values[0, 2*j:2*j+2], row[list(METRICS)].to_numpy(float),
                                        atol=1e-12, rtol=0), "M2 scores")
            for k, metric in enumerate(METRICS):
                lo, hi = np.quantile(diff[1:10001, k], [.025, .975])
                d = diff[10001:, k]
                summary.append(dict(season=year, mix=mix, metric=metric, v4=values[0, k],
                                    broader=values[0, 2+k], market=values[0, 4+k],
                                    delta=diff[0, k], lo=lo, hi=hi, positive=(d > 0).sum(),
                                    omit_min=d.min(), omit_max=d.max()))
            omitted.append(pd.DataFrame(dict(season=year, mix=mix, week_start=weeks,
                                             brier=diff[10001:, 0], logloss=diff[10001:, 1])))
    return pd.DataFrame(summary), pd.concat(weekly, ignore_index=True), pd.concat(omitted, ignore_index=True)
