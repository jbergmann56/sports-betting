"""M5d.6. Matched V4 and normalized archived spread-price losses by source."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_book_validation as bv
from scripts.research.ncaabb import spread_calendar_validation as cv
from scripts.research.ncaabb import spread_common_weeks as cw
from scripts.research.ncaabb import spread_disjoint_books as db
from scripts.research.ncaabb import spread_current_components as m4d
from scripts.research.ncaabb.spread_price_mix import require, verified

KEYS = ("effects", "omissions", "weekly", "coverage")
TERMS = ("v4", "market", "constant", "gap", "market_minus_half", "equal_part", "unequal_part")


def losses(g):
    require(g.market.between(0, 1).all() and g.error.between(0, 1e-9).all()
            and g.status.eq("included").all() and g.lead.gt(0).all()
            and g.equal.notna().all() and g.loc[g.equal, "market"].eq(.5).all(),
            "unverified market")
    a, b = (g.v4-g.y)**2, (g.market-g.y)**2
    gap = a-b
    return pd.DataFrame(dict(v4=a, market=b, constant=.25, gap=gap, market_minus_half=b-.25,
                             equal_part=gap.where(g.equal, 0), unequal_part=gap.where(~g.equal, 0)))


def summarize(t, reference, prior):
    mask = t.eligible & cw.common_mask(t) & t.model_week.gt(8) & t.season.le(2023)
    h = t[mask]
    q = reference.loc[h.index]
    require(len(q) == len(h) == 5173 and q.index.equals(h.index)
            and q.book.equals(h.spread_bookmaker) and q.week.equals(h.week)
            and q.season.equals(h.season), "quote link")
    cv.match(q[["v4", "y", "lead"]].to_numpy(), h[["v4", "y", "lead"]].to_numpy())
    rng = np.random.default_rng(27052025)
    source = prior[3].set_index(["season", "sample"])
    tables, coverage, series = [], [], {}
    out = prior[1][["season", "week", *db.GROUPS]].copy()
    for year, v in h.groupby("season"):
        weeks = out.loc[out.season == year, "week"]
        require(len(weeks) == 21, "calendar")
        ix = rng.integers(21, size=(10000, 21))
        vals, sums = {}, {}
        for name, group in zip(db.GROUPS, db.split(v), strict=True):
            g = q.loc[group.index]
            ref = source.loc[(year, name)]
            require(sha256("\n".join(sorted(g.index)).encode()).hexdigest() == ref.id_sha256,
                    "02:00 membership")
            scores = losses(g)
            table = scores.assign(games=1, equal_games=g.equal.astype(int)).groupby(g.week).sum()
            table = table.reindex(weeks, fill_value=0)
            cv.match(table.games, out.loc[out.season == year, name])
            tables.append(table.reset_index().assign(season=year, sample=name))
            w = table[["games", *TERMS]].to_numpy()
            total = w.sum(axis=0)
            z = sums[name] = np.vstack([total, w[ix].sum(axis=1), total-w])
            require((z[:, 0] > 0).all() and np.isfinite(z).all(), "unsupported draw")
            a = vals[name] = z[:, 1:]/z[:, :1]
            cv.match(a[:, 3], a[:, 0]-a[:, 1])
            cv.match(a[:, 3], a[:, 5]+a[:, 6])
            for label, sub in [("both", g), ("equal", g[g.equal]), ("unequal", g[~g.equal])]:
                block = scores.loc[sub.index]
                coverage.append(dict(season=year, sample=name, prices=label, games=len(sub),
                                     weeks=sub.week.nunique(), covers=int(sub.y.sum()),
                                     mean_v4=sub.v4.mean(), mean_market=sub.market.mean(),
                                     actual=sub.y.mean(), min_market=sub.market.min(),
                                     max_market=sub.market.max(), max_ledger_error=sub.error.max(),
                                     v4=block.v4.mean(), market=block.market.mean(), gap=block.gap.mean(),
                                     min_draw=z[1:10001, 0].min() if label == "both" else None))
        cv.match(sums["all_books"], sums["draftkings"]+sums["other"])
        vals["dk_minus_other"] = vals["draftkings"]-vals["other"]
        series[year] = vals
    rows = []
    for name, a in series[2022].items():
        b = series[2023][name]
        delta = bv.contrast(a, b)
        for j, term in enumerate(TERMS):
            row = dict(sample=name, term=term)
            for key, mat in [("baseline", a), ("later", b), ("change", delta)]:
                row[key], row[key+"_lo"], row[key+"_hi"] = bv.estimates(mat[:, j])
            if term == "v4":
                ref = prior[0].query("sample == @name and term == 'brier'")
                cv.match(ref[["change", "change_lo", "change_hi"]].to_numpy(), bv.estimates(delta[:, j]))
                cv.match(prior[1][name+"_brier"], delta[10001:, j])
            omit = delta[10001:, j]
            out[name+"_"+term] = omit
            rows.append(dict(**row, positive=(omit > 0).sum(), negative=(omit < 0).sum(),
                             omit_min=omit.min(), omit_max=omit.max()))
        out[name+"_later_gap"] = np.r_[np.repeat(b[0, 3], 21), b[10001:, 3]]
    return pd.DataFrame(rows), out, pd.concat(tables, ignore_index=True), pd.DataFrame(coverage)


def analyze(package, repo=Path(".")):
    x, _ = verified(package)
    cohort = m4d.ph.cohort(package, x)
    reference = cohort[cohort.phase == "current"]
    prior = db.analyze(package, reference, repo)
    for key, frame in zip(db.KEYS, prior, strict=True):
        path = repo/"docs/research/implementations"/f"2026-12-28-ncaabb-02-{key}.csv"
        require(path.read_bytes() == frame.to_csv(index=False).encode(), "02:00 checkpoint")
    t, _, _ = cv.audit(package, reference)
    return summarize(t, reference, prior)
