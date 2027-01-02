"""M6a and M6b. Split equal-price spread Brier excess within book groups, then weight."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_disjoint_market as dm
from scripts.research.ncaabb import spread_equal_book_mix as em
from scripts.research.ncaabb.spread_price_mix import require

KEYS = ("effects", "weekly", "omissions", "coverage")
TERMS = ("variance", "mean_square", "mean_alignment", "covariance_cost",
         "distance", "alignment", "alignment_minus_distance",
         "covariance_cost_minus_variance", "gap")
IDS = {2022: "7f4244d9818d249ccb69fb6df258648688ec305b8543d86a1c73aa322bc58023",
       2023: "7d44923aac21d2d4ec4fc2a32f31b7866849256782266f7bd6ba031a518a7f4e"}


def components(a):
    require(np.isfinite(a).all() and (a[:, 0] > 0).all(), "unsupported group")
    x, y, xx, xy, loss = (a[:, 1:]/a[:, :1]).T
    var = xx-x*x
    require((var >= -1e-14).all(), "negative variance")
    mean = -2*x*y
    cov = -2*(xy-x*y)
    dm.cv.match(var+x*x+mean+cov, loss-.25)
    return np.column_stack([var, x*x, mean, cov, xx, -2*xy, -2*xy-xx, cov-var, loss-.25])


def summarize(g, prior):
    effects, deletions, coverage = prior
    out = deletions[["season", "week", "equal_games"]].copy()
    require(g.index.is_unique and len(g) == 5173 and g.y.isin([0, 1]).all()
            and g.v4.between(0, 1).all() and g.book.notna().all(), "bad inputs")
    dm.losses(g)
    eq = g[g.equal]
    require(len(eq) == 4123, "equal population")
    rng = np.random.default_rng(27052025)
    annual, tables, audit = {}, [], []
    for i, year in enumerate((2022, 2023)):
        h = eq[eq.season == year]
        digest = sha256("\n".join(sorted(h.index)).encode()).hexdigest()
        require(digest == IDS[year], "membership")
        grid = out.loc[out.season == year, "week"]
        require(len(grid) == 21 and grid.is_unique and grid.is_monotonic_increasing, "calendar")
        ix = rng.integers(21, size=(10000, 21))
        parts = {}
        week_counts = np.zeros(21)
        for j, key in enumerate(em.EQUAL):
            w = h[h.book.eq("draftkings") == (j == 0)]
            x, y = w.v4-.5, w.y-.5
            sums = pd.DataFrame(dict(n=1, x=x, y=y, xx=x*x, xy=x*y, loss=(x-y)**2))
            weekly = sums.groupby(w.week).sum().reindex(grid, fill_value=0)
            require(len(w) == weekly.n.sum() == em.COUNTS[i, j], "group coverage")
            tables.append(weekly.reset_index().assign(season=year, group=key))
            week_counts += weekly.n.to_numpy()
            a = weekly.to_numpy()
            full = a.sum(axis=0)
            draws = np.vstack([full, a[ix].sum(axis=1), full-a])
            mat = components(draws)
            ref = coverage[(coverage.season == year) & (coverage.group == key)]
            dm.cv.match(ref[["v4", "fixed_share"]].to_numpy(), [mat[0, -1]+.25, em.WEIGHTS[j]])
            parts[key] = mat*em.WEIGHTS[j]
            audit.append(dict(season=year, group=key, games=len(w), weight=em.WEIGHTS[j],
                              mean_p=w.v4.mean(), cover=w.y.mean(), sd_p=w.v4.std(ddof=0),
                              cov=(x*y).mean()-x.mean()*y.mean(), active=(weekly.n > 0).sum(),
                              min_draw=draws[1:10001, 0].min(), min_omit=draws[10001:, 0].min(),
                              season_id_sha256=digest))
        dm.cv.match(week_counts, out.loc[out.season == year, "equal_games"])
        parts["fixed"] = sum(parts.values())
        annual[year] = parts
    rows = []
    for name, a in annual[2022].items():
        b = annual[2023][name]
        change = dm.bv.contrast(a, b)
        dm.cv.match(change[:, :4].sum(axis=1), change[:, -1])
        for j, term in enumerate(TERMS):
            row = dict(group=name, term=term)
            for k, v in (("baseline", a), ("later", b), ("change", change)):
                row[k], row[k+"_lo"], row[k+"_hi"] = dm.bv.estimates(v[:, j])
            omitted = change[10001:, j]
            out[name+"_"+term] = omitted
            if name == "fixed" and term == "gap":
                ref = effects.query("method == 'equal_fixed' and term == 'gap'").iloc[0]
                for k in ("baseline", "later", "change"):
                    for suffix in ("", "_lo", "_hi"):
                        col = suffix[1:] if k == "change" and suffix else k+suffix
                        dm.cv.match(row[k+suffix], ref[col])
                dm.cv.match(omitted, deletions.equal_fixed_gap)
            rows.append(dict(**row, positive=(omitted > 0).sum(), negative=(omitted < 0).sum(),
                             omit_min=omitted.min(), omit_max=omitted.max()))
    return pd.DataFrame(rows), pd.concat(tables, ignore_index=True), out, pd.DataFrame(audit)


def analyze(package, repo=Path(".")):
    prior = em.analyze(package, repo)
    for key, frame in zip(em.KEYS, prior, strict=True):
        path = repo/"docs/research/implementations"/f"2026-12-28-ncaabb-06-{key}.csv"
        require(path.read_bytes() == frame.to_csv(index=False).encode(), "06:00 checkpoint")
    x, _ = dm.verified(package)
    all_games = dm.m4d.ph.cohort(package, x)
    current = all_games[all_games.phase == "current"]
    t, _, _ = dm.cv.audit(package, current)
    h = t[t.eligible & dm.cw.common_mask(t) & t.model_week.gt(8) & t.season.le(2023)]
    return summarize(current.loc[h.index], prior)
