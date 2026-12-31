"""M8e. Within-week joint support, separating marginal from simultaneous proximity."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist

from scripts.research.ncaabb import spread_calendar_bin_sensitivity as m
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("weeks", "summary", "omissions", "grids")
PIN = "9b159c3fde8f820c9a11761a83fc0c5a90ce759ef5b24a6920be706e426c3b38"
COUNTS = ["games", "possible", "start_only", "move_only", "both", "neither",
          "peers", "pairs", "fixed", "shifted"]
MINS = ["closest", "move_if_start", "start_if_move"]


def distances(t, a, width):
    require(width in (.25, .5, 1.) and all(x.ndim == 2 and x.shape[1] == 2 and
            len(x) and np.isfinite(x).all() for x in (t, a)), "invalid data")
    s, d = (cdist(t[:, i:i+1], a[:, i:i+1]) for i in range(2))
    left, right = s <= width+1e-12, d <= width+1e-12
    joint = left & right

    def count(mask):
        return int(mask.any(0).sum()+mask.any(1).sum())

    row = dict(games=len(t)+len(a), possible=s.size, start_only=(left & ~right).sum(),
               move_only=(right & ~left).sum(), both=joint.sum(), neither=(~left & ~right).sum(),
               closest=np.maximum(s, d).min(), move_if_start=d[left].min() if left.any() else np.nan,
               start_if_move=s[right].min() if right.any() else np.nan, peers=count(joint))
    for name, offset in (("fixed", 0.), ("shifted", width/2)):
        # Digitize independently of the floor-based M8d implementation.
        edges = np.arange(offset, max(t.max(), a.max())+width, width)
        u, v = np.digitize(t, edges), np.digitize(a, edges)
        same = (u[:, None] == v[None, :]).all(axis=2)
        require(not (same & ~joint).any(), "outside tolerance")
        row[name] = count(same)
    return row


def totals(frame):
    return dict(**frame[COUNTS].sum().to_dict(), **frame[MINS].min().to_dict(),
                active=len(frame), supported_weeks=int((frame.both > 0).sum()))


def analyze(package, repo=Path(".")):
    root = repo/"docs/research/implementations"
    peer = root/"2026-12-30-ncaabb-22-weeks.csv"
    bins = root/"2026-12-31-ncaabb-01-cells.csv"
    require(sha256(peer.read_bytes()).hexdigest() == m.cells.PIN and
            sha256(bins.read_bytes()).hexdigest() == PIN, "prior inputs")
    prior = pd.read_csv(peer, parse_dates=["week"]).set_index(["year", "width", "week"])
    c = pd.read_csv(bins, parse_dates=["week"])
    counts = (c.nt+c.na).where(c.mass > 0, 0).groupby([c.year, c.width, c.offset, c.week]).sum()
    weekly, summary, deletions, checks = [], [], [], []
    draws_by_year = {}
    for year, z, grid, freq, baseline in m.loss.cohort(package, repo):
        draws_by_year[year] = {}
        for width in (.25, .5, 1.):
            rows = []
            for week, h in z.groupby("week"):
                xy = h[["start", "move"]].values
                row = distances(xy[h.reduced], xy[~h.reduced], width)
                old = prior.loc[year, width, week]
                require(row["games"] == old.nt+old.na and row["peers"] == old.peer_t+old.peer_a
                        and abs(row["closest"]-old.closest) < 1e-12, "M8a mismatch")
                for k, offset in (("fixed", 0.), ("shifted", width/2)):
                    require(row[k] == counts.loc[year, width, offset, week], "M8d mismatch")
                rows.append(dict(week=week, pairs=int(old.pairs), **row))
            f = pd.DataFrame(rows).set_index("week")
            meta = dict(year=year, width=width)
            weekly.append(f.reset_index().assign(**meta))
            om = pd.DataFrame([totals(f[f.index != week]) for week in grid], index=grid)
            deletions.append(om.rename_axis("omitted").reset_index().assign(**meta))
            full = totals(f)
            require(full["games"] == len(z), "sample")
            summary.append(dict(**meta, **full, min_left=om.games.min(), max_left=om.games.max(),
                                min_pairs=om.pairs.min(), max_pairs=om.pairs.max(),
                                best_after=om.closest.min(), worst_after=om.closest.max()))
            for k in ("fixed", "shifted", "peers"):
                sizes = f[k].reindex(grid, fill_value=0).to_numpy()
                n = freq@sizes
                np.testing.assert_array_equal(n[-21:], om[k])
                draws_by_year[year][width, k] = n
    for (width, method), later in draws_by_year[2025].items():
        earlier = draws_by_year[2024][width, method]
        checks.append(dict(width=width, method=method, games24=int(earlier[0]), games25=int(later[0]),
                           joint_draws=int(((earlier[1:10001]>0) & (later[1:10001]>0)).sum()),
                           joint_omissions=int(((earlier[-21:]>0) & (later[0]>0)).sum()+
                                               ((later[-21:]>0) & (earlier[0]>0)).sum())))
    return (pd.concat(weekly, ignore_index=True), pd.DataFrame(summary),
            pd.concat(deletions, ignore_index=True), pd.DataFrame(checks))
