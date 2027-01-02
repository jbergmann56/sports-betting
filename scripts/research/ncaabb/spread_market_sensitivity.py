"""December 20 M3. Fixed forecast comparisons on predeclared price subsets."""
import hashlib

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_market import compare, intervals, losses, paired, require


def verified(package):
    x, audit = paired(package)
    base = compare(x)
    for table, digest in [
        (base, "97bd0822af7294d5b3976ba706604f460df6bcee5af6180183bae86ec040ee25"),
        (audit, "e574eb030d43c2efb974556802b36d6470b8ab0d4de8766796921301ef1fcc4b"),
    ]:
        require(hashlib.sha256(table.to_csv(index=False).encode()).hexdigest() == digest,
                "opening prices, membership or scores changed")
    require(x.missing_max.sum() == 226 and x.book.nunique() == 14, "source coverage")
    return x, base


def analyze(x, base):
    masks = {"known_max": ~x.missing_max, "equal": x.equal, "unequal": ~x.equal}
    masks.update({"omit_"+book: x.book.ne(book) for book in sorted(x.book.unique())})
    keys = ["v4", "broader", "half"]
    market = losses(x, "market")
    differences = pd.concat([(losses(x, key)-market).add_prefix(key+"_") for key in keys], axis=1)
    sizes, rows = [], []
    for subset, mask in masks.items():
        part = x[mask]
        require(set(part.season) == {2022, 2023}, "missing season")
        for sample, g in [("pooled", part), *part.groupby("season")]:
            d = differences.loc[g.index]
            n, by_year, lo, hi, low, high = intervals(g, d, "week")
            sizes.append(dict(subset=subset, sample=sample, games=len(g), first=g.game_date.min(),
                              last=g.game_date.max(), dates=g.game_date.nunique(), weeks=n,
                              weeks_by_season=by_year, books=g.book.nunique(), equal=int(g.equal.sum()),
                              missing_max=int(g.missing_max.sum()), covers=int(g.y.sum()),
                              observed=g.y.mean(), market_mean=g.market.mean(), market_sd=g.market.std(ddof=0),
                              market_brier=market.loc[g.index, "brier"].mean(),
                              market_logloss=market.loc[g.index, "logloss"].mean(),
                              id_sha256=hashlib.sha256("\n".join(sorted(g.index)).encode()).hexdigest()))
            for k, key in enumerate(keys):
                row = dict(subset=subset, sample=sample, forecast=key, games=len(g),
                           bias=g[key].mean()-g.y.mean())
                for j, metric in enumerate(market.columns):
                    i = 2*k+j
                    require(d.columns[i] == key+"_"+metric, "contrast order")
                    for suffix, value in zip(["delta", "lo", "hi", "omit_min", "omit_max"],
                                             [d.iloc[:, i].mean(), lo[i], hi[i], low[i], high[i]]):
                        row[metric+"_"+suffix] = value
                rows.append(row)
    support, results = pd.DataFrame(sizes), pd.DataFrame(rows)
    # Price strata partition once. Each game survives thirteen of fourteen omissions.
    for row in base[base.forecast.isin(keys)].itertuples():
        q = results[results['sample'].eq(row.sample) & results.forecast.eq(row.forecast)]
        for sel, repeats in [(q.subset.isin(["equal", "unequal"]), 1), (q.subset.str.startswith("omit_"), 13)]:
            t = q[sel]
            require(t.games.sum() == repeats*row.games, "partition size")
            for metric in ("brier_delta", "logloss_delta"):
                require(abs(np.average(t[metric], weights=t.games)-getattr(row, metric)) < 1e-12,
                        "partition loss")
    return support, results
