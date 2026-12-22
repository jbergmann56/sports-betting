"""M3j. Trace exact weekly V4 gap ties to archived routing and market equality."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_week_auc import KEYS, counts, require, verified

FIELDS = ["season", "prices", "route", "level", "same_forecast", "same_market"]
METRICS = ["pairs", "wins", "ties", "losses", "extra_ties_abs_1em12"]


def classify(g):
    """Explicit cover × noncover pairs, including all-tied blocks."""
    pos, neg = g[g.y == 1], g[g.y == 0]

    def sides(field):
        return pos[field].to_numpy()[:, None], neg[field].to_numpy()[None, :]

    a, b = sides("fallback_level")
    i, j = sides("evidence_segment")
    p, q = sides("v4")
    m, n = sides("market")
    d = (p-m)-(q-n)
    require(np.isfinite(d).all(), "invalid gap")
    route = np.where(a != b, "different_level", np.where(i == j, "same_key", "different_key"))
    data = dict(route=route, level=np.where(a == b, a, "mixed"), same_forecast=p == q,
                same_market=m == n, pairs=np.ones_like(d, dtype=int), wins=d > 0,
                ties=d == 0, losses=d < 0,
                extra_ties_abs_1em12=(d != 0) & (np.abs(d) <= 1e-12))
    return pd.DataFrame({k: v.ravel() for k, v in data.items()})


def analyze(package, repo=Path(".")):
    x, _ = verified(package)  # includes P4 one-to-one join and earlier-season checks
    require(x.index.is_unique and len(x) == 10233 and
            x[["fallback_level", "evidence_segment", "v4", "market", "week"]].notna().all().all(),
            "routing coverage")
    path = repo/"docs/research/implementations/2026-12-21-ncaabb-06-support.csv"
    require(sha256(path.read_bytes()).hexdigest() ==
            "7458845b6f84e538c0532657331736136618b6963121fbe1340247cc60979b9b", "M3g pin")
    ref = pd.read_csv(path).set_index(["season", "prices", "forecast"])
    rows, detail = [], []
    for (year, equal), z in x.groupby(["season", "equal"]):
        prices = "equal" if equal else "unequal"
        groups = [w for _, w in z.groupby("week")]
        for key in KEYS:
            weekly = np.array([counts(w, key) for w in groups])
            pairs, wins, ties, unpaired = weekly.sum(axis=0)
            require(ref.loc[year, prices, key].tolist() ==
                    [len(z), unpaired, (weekly[:, 0] > 0).sum(), pairs, wins, ties, pairs-wins-ties],
                    "M3g control")
        for w in groups:
            u = classify(w)
            require(tuple(u[METRICS[:3]].sum()) == counts(w, "v4")[:3], "weekly V4 pairs")
            if len(u):
                detail.append(u.assign(season=year, prices=prices).groupby(FIELDS)[METRICS].sum())
        routes = z.groupby(["fallback_level", "evidence_segment"]).v4.nunique()
        rows.append(dict(season=year, prices=prices, games=len(z), keys=len(routes),
                         keys_with_multiple_scores=(routes > 1).sum(), forecasts=z.v4.nunique(),
                         markets=z.market.nunique(), gaps=(z.v4-z.market).nunique()))
    table = pd.concat(detail).groupby(level=FIELDS).sum().reset_index()
    require(table.pairs.sum() == 517807 and
            (table.wins+table.ties+table.losses).equals(table.pairs), "coverage")
    return table, pd.DataFrame(rows)
