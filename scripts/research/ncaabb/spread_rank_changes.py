"""M3l. Decompose V4 minus broader AUC on identical weekly spread comparisons."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_weeks as m3i
from scripts.research.ncaabb.spread_equal_weeks import KEYS, STRATA, WEIGHTS, m3g, m3h, require

# Row = broader, column = V4. A loss means the noncover had the larger gap.
LABELS = ("loss", "tie", "win")
CELLS = [f"{a}_{b}" for a in LABELS for b in LABELS]
TERMS = ("broken", "introduced", "reversed", "net")


def matrix(z):
    gaps = z[["broader", "v4"]].sub(z.market, axis=0).to_numpy()
    require(np.isfinite(gaps).all() and z.y.isin([0, 1]).all(), "weekly inputs")
    pos = z.y.eq(1).to_numpy()
    ranks = np.sign(gaps[pos, None, :]-gaps[None, ~pos, :]).astype(int)+1
    table = np.bincount((3*ranks[..., 0]+ranks[..., 1]).ravel(), minlength=9)
    for key, axis in (("broader", 1), ("v4", 0)):
        loss, tie, win = table.reshape(3, 3).sum(axis=axis)
        require((table.sum(), win, tie) == m3g.counts(z, key)[:3], "M3g weekly counts")
    return table


def distribution(a, draws, equal):
    n = a.sum(axis=1)
    if equal:
        a = np.divide(a, n[:, None], out=np.zeros_like(a, dtype=float), where=n[:, None] > 0)
    total = a.sum(axis=0)
    s = np.vstack([total, a[draws].sum(axis=1), total-a])
    denom = s.sum(axis=1, keepdims=True)
    require((denom > 0).all(), "unsupported sample")
    return s/denom


def effects(p):
    # A broken or newly introduced tie changes credit by half a point.
    broken = .5*(p[..., 5]-p[..., 3])
    introduced = .5*(p[..., 1]-p[..., 7])
    reversed_rank = p[..., 2]-p[..., 6]
    return np.stack([broken, introduced, reversed_rank, broken+introduced+reversed_rank], axis=-1)


def analyze(x, repo=Path(".")):
    folder = repo/"docs/research/implementations"
    anchors = []
    for file, digest in (
        ("2026-12-21-ncaabb-06-auc", "d666d76c7b5b9a7d0167618ea0ea4d1e18d8193a68631599d67650a7ebb38644"),
        ("2026-12-21-ncaabb-23-effects", "d6a751d4a314f8814c4dd8299586bd9080cdbd39e86bf73e792a7f73cb1f081c"),
    ):
        path = folder/(file+".csv")
        require(sha256(path.read_bytes()).hexdigest() == digest, file)
        anchors.append(pd.read_csv(path).set_index(["prices", "forecast"]))
    require(len(x) == 10233 and set(x.season) == {2022, 2023}, "cohort")
    rng, r1, r2 = (np.random.default_rng(27052025) for _ in range(3))
    summary, weekly, omissions = [], [], []
    for year, g in x.groupby("season"):
        weeks = sorted(g.week.unique())
        require(len(weeks) == 22, "calendar")
        draws = rng.integers(22, size=(10000, 22))
        groups = []
        for equal, label in zip((True, False), STRATA[:2], strict=True):
            a = []
            for w in weeks:
                z = g[(g.equal == equal) & (g.week == w)]
                counts = matrix(z)
                a.append(counts)
                weekly.append(dict(season=year, week_start=w.date().isoformat(), prices=label,
                                   games=len(z), pairs=counts.sum(), **dict(zip(CELLS, counts, strict=True))))
            groups.append(np.array(a))
        for j, (method, ref) in enumerate((("pairs", m3h.masses(g, weeks, r1)),
                                           ("weeks", m3i.equal_weeks(g, weeks, r2, [])))):
            probs = [distribution(a, draws, j == 1) for a in groups]
            probs.append(WEIGHTS[0]*probs[0]+WEIGHTS[1]*probs[1])
            p = np.stack(probs, axis=1)
            vals = effects(p)
            auc = .5+ref[..., 1]-.5*ref[..., 0]
            v, b = (auc[..., KEYS.index(key)] for key in ("v4", "broader"))
            require(np.allclose(vals[..., 3], v-b, atol=1e-12, rtol=0), "AUC difference")
            for k, prices in enumerate(STRATA):
                for key, view in (("v4", v), ("broader", b)):
                    anchor = anchors[j].loc[(prices, key), f"auc_{year}"]
                    require(abs(view[0, k]-anchor) < 1e-12, "published AUC")
                for i, term in enumerate(TERMS):
                    values = vals[:, k, i]
                    lo, hi = np.quantile(values[1:10001], [.025, .975])
                    d = values[10001:]
                    summary.append(dict(season=year, method=method, prices=prices, component=term,
                                        v4=v[0, k], broader=b[0, k], change=values[0], lo=lo, hi=hi,
                                        positive_omissions=(d > 0).sum(), omit_min=d.min(), omit_max=d.max()))
                for w, row in zip(weeks, vals[10001:, k], strict=True):
                    omissions.append(dict(season=year, week_start=w.date().isoformat(), method=method,
                                          prices=prices, **dict(zip(TERMS, row, strict=True))))
    detail = pd.DataFrame(weekly)
    require(detail.pairs.sum() == 517807 and detail.games.sum() == len(x), "pair coverage")
    return pd.DataFrame(summary), detail, pd.DataFrame(omissions)
