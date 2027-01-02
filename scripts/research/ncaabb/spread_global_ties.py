"""M3k. Resample the contribution of global fallback pairs to V4 gap ties."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_weeks as m3i
from scripts.research.ncaabb.spread_equal_weeks import KEYS, STRATA, WEIGHTS, m3h, require, verified
from scripts.research.ncaabb.spread_gap_ties import classify

PARTS = ("both_global", "remainder", "total")
METHODS = ("pairs", "weeks")


def shares(rows, draws):
    """Rows are pair counts, both-global ties and remaining ties per week."""
    n = rows[:, 0]
    require((rows >= 0).all() and (rows[:, 1:].sum(axis=1) <= n).all(), "tie counts")
    valid = n > 0
    equal = np.zeros_like(rows, dtype=float)
    equal[valid] = rows[valid]/n[valid, None]
    out = []
    for data in (rows, equal):
        full = data.sum(axis=0)
        agg = np.vstack([full, data[draws].sum(axis=1), full-data])
        require((agg[:, 0] > 0).all(), "no supported weeks")
        rates = agg[:, 1:]/agg[:, :1]
        out.append(np.column_stack([rates, rates.sum(axis=1)]))
    return np.stack(out, axis=1)


def analyze(x, repo=Path(".")):
    folder = repo/"docs/research/implementations"

    def read(name, digest):
        path = folder/(name+".csv")
        require(sha256(path.read_bytes()).hexdigest() == digest, name)
        return pd.read_csv(path)

    prior = read("2026-12-22-ncaabb-00-pairs",
                 "18c9eeba7d635581341981d0f0b0faae62d2cfb4802b08fbe1e244b738cced2c")
    anchors = [
        read("2026-12-21-ncaabb-22-attribution",
             "a8917df8f66fc63242295056955cf5a1f0091b208adadfa7b4ead9d414237c96"),
        read("2026-12-21-ncaabb-23-effects",
             "d6a751d4a314f8814c4dd8299586bd9080cdbd39e86bf73e792a7f73cb1f081c")]
    rng, pair_rng, week_rng = (np.random.default_rng(27052025) for _ in range(3))
    samples, weekly, calendar = {}, [], []
    require(len(x) == 10233 and set(x.season) == {2022, 2023}, "cohort")
    for year, g in x.groupby("season"):
        weeks = sorted(g.week.unique())
        require(len(weeks) == 22, "weeks")
        calendar.extend((year, w.date().isoformat()) for w in weeks)
        draws = rng.integers(22, size=(10000, 22))
        groups = []
        for equal, label in zip((True, False), STRATA[:2], strict=True):
            ref = prior[(prior.season == year) & (prior.prices == label)]
            rows = []
            for w in weeks:
                games = g[(g.week == w) & (g.equal == equal)]
                u = classify(games)
                glob = u.level.eq("Global")
                n, gt, rt = len(u), u.loc[glob, "ties"].sum(), u.loc[~glob, "ties"].sum()
                rows.append([n, gt, rt])
                weekly.append(dict(season=year, week_start=w.date().isoformat(), prices=label,
                                   games=len(games), pairs=n, global_pairs=glob.sum(),
                                   both_global=gt, remainder=rt))
            a = np.array(rows, dtype=int)
            require(a.sum(axis=0).tolist() == [ref.pairs.sum(), ref[ref.level == "Global"].ties.sum(),
                    ref[ref.level != "Global"].ties.sum()], "M3j")
            groups.append(shares(a, draws))
        groups.append(WEIGHTS[0]*groups[0]+WEIGHTS[1]*groups[1])
        s = samples[year] = np.stack(groups, axis=2)
        for j, ref in enumerate([m3h.masses(g, weeks, pair_rng),
                                 m3i.equal_weeks(g, weeks, week_rng, [])]):
            require(np.allclose(s[:, j, :, 2], 1-ref[:, :, KEYS.index("v4"), 0],
                                atol=1e-12, rtol=0), "untied complement")
            anchor = anchors[j].query("forecast == 'v4'").set_index("prices")
            require(np.allclose(s[0, j, :, 2], 1-anchor.loc[list(STRATA), f"untied_{year}"],
                                atol=1e-12, rtol=0), "published shares")
    a, b = samples[2022], samples[2023]
    delta = b[:10001]-a[:10001]
    drops = np.concatenate([b[:1]-a[10001:], b[10001:]-a[:1]])
    omissions = pd.DataFrame(calendar, columns=["season", "week_start"])
    stats = []
    for j, method in enumerate(METHODS):
        for k, prices in enumerate(STRATA):
            for i, term in enumerate(PARTS):
                d = drops[:, j, k, i]
                row = dict(method=method, prices=prices, component=term)
                for name, data in (("s2022", a), ("s2023", b), ("change", delta)):
                    v = data[:10001, j, k, i]
                    row[name] = v[0]
                    row[name+"_lo"], row[name+"_hi"] = np.quantile(v[1:], [.025, .975])
                row.update(negative_omissions=(d < 0).sum(), omit_min=d.min(), omit_max=d.max())
                stats.append(row)
                omissions["_".join([method, prices, term])] = d
    return pd.DataFrame(stats), pd.DataFrame(weekly), omissions
