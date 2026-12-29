"""M6g. Fixed halfway shrinkage on the M6e population and M6f draws."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_attribution as prev

m = prev.prev
match = prev.match
KEYS = ("effects", "omissions", "changes")
PINS = ("2f60c7f64fc68b607cc2e1405f97205557b1fcf35063565e1fd20a07287e3ca9",
        "d69c27b0b18e97042dd4caf814effbe62a6c87a13045a04d195445edad9f2eb8")
MODELS = ("v4", "broader", "constant", "midpoint")
TERMS = ("brier", "logloss", "within", "weekly_means")


def forecasts(g):
    if not g.y.isin([0, 1]).all() or not g.index.is_unique:
        raise ValueError("invalid game or outcome")
    p = g[["v4", "broader"]].assign(constant=.5, midpoint=(g.v4+.5)/2)
    if not ((p > 0) & (p < 1)).all().all():
        raise ValueError("undefined log loss")
    match(p.v4.rank(), p.midpoint.rank())
    match((p.midpoint-g.y)**2, ((p.v4-g.y)**2+.25)/2-(p.v4-.5)**2/4)
    return p


def scores(g, grid, mult):
    """Pool game sums over resampled weeks before applying fixed group weights."""
    p = forecasts(g)
    y = g.y
    cy = y-y.groupby(g.week).transform("mean")
    rows, changes, earlier_year = [], [], {}
    for key in MODELS:
        x = p[key]
        err = x-y
        mean = err.groupby(g.week).transform("mean")
        cx = x-x.groupby(g.week).transform("mean")
        loss = -np.where(y == 1, np.log(x), np.log1p(-x))
        data = pd.DataFrame(dict(n=1, brier=err**2, logloss=loss, within=(err-mean)**2,
                                 weekly_means=mean**2, vp=cx**2, vy=cy**2, cov=cx*cy))
        weekly = data.groupby(g.week).sum().reindex(grid, fill_value=0)
        match(weekly.n.sum(), len(g))
        totals = mult @ weekly.to_numpy()
        if (totals[:, 0] <= 0).any():
            raise ValueError("unsupported week sample")
        rows.append(totals[:, 1:]/totals[:, :1])
    return np.stack(rows)


def validate(arr):
    if not np.isfinite(arr).all():
        raise ValueError("nonfinite comparison")
    match(arr[:, :, 0], arr[:, :, 2]+arr[:, :, 3])
    match(arr[:, :, 2], arr[:, :, 4]+arr[:, :, 5]-2*arr[:, :, 6])
    v, _, c, mid = arr
    match(c[:, 0], .25)
    match(c[:, 1], np.log(2))
    match(mid[:, 4], v[:, 4]/4)
    match(mid[:, 6], v[:, 6]/2)
    if (v[:, 4:6] <= 0).any():
        raise ValueError("undefined correlation")

    def corr(z):
        return z[:, 6]/np.sqrt(z[:, 4]*z[:, 5])
    match(corr(mid), corr(v))


def superior(upper, omissions):
    return bool(np.isfinite(upper) and upper < 0 and len(omissions) == 21
                and np.isfinite(omissions).all() and np.all(omissions < 0))


def summarize(eq, repo=Path(".")):
    tables = prev.summarize(eq, repo)
    for t, pin in zip(tables, PINS, strict=True):
        if sha256(t.to_csv(index=False).encode()).hexdigest() != pin:
            raise ValueError("M6f reference mismatch")
    baseline = tables[0].set_index(["method", "term"])
    omitted = tables[1]
    out = omitted[["season", "week", "equal_games"]].copy()
    g = m.checked(eq)
    rows, changes, earlier_year = [], [], {}
    rng = np.random.default_rng(27052025)
    for year in (2022, 2023):
        mask = out.season == year
        grid = pd.to_datetime(out.loc[mask, "week"])
        mult = m.draw_weights(rng, out.season, year)
        h = g[g.season == year]
        dk = h.book.eq("draftkings")
        bov = h[h.book.eq("bovada")]
        out.loc[mask, "bovada_games"] = bov.groupby("week").size().reindex(grid, fill_value=0).values
        fixed = sum(w*scores(z, grid, mult)
                    for w, z in zip(m.ws.WEIGHTS, (h[dk], h[~dk]), strict=True))
        for method, n, a in (("fixed", len(h), fixed), ("bovada", len(bov), scores(bov, grid, mult))):
            validate(a)
            for j, term in enumerate(TERMS):
                if term != "logloss":
                    earlier = a[1, :, j]-a[0, :, j]
                    if year == 2022:
                        match(earlier, 0)
                    else:
                        ref = baseline.loc[(method, term)]
                        match([earlier[0], *np.percentile(earlier[1:10001], [2.5, 97.5])],
                              [ref.change, ref.lo, ref.hi])
                        match(earlier[10001:], omitted[method+"_"+term])
                for i, model in enumerate(MODELS[:-1]):
                    x = a[-1, :, j]-a[i, :, j]
                    # Secondary contrast. Match draws across models but not seasons.
                    key = method, model, term
                    if year == 2022:
                        earlier_year[key] = x
                    else:
                        shift = x-earlier_year[key]
                        low, high = np.percentile(shift[1:10001], [2.5, 97.5])
                        deleted = shift[10001:]
                        changes.append(dict(method=method, reference=model, term=term,
                                            change=shift[0], lo=low, hi=high,
                                            negative=int((deleted < 0).sum()),
                                            positive=int((deleted > 0).sum()),
                                            omit_min=deleted.min(), omit_max=deleted.max()))
                    lo, hi = np.percentile(x[1:10001], [2.5, 97.5])
                    leave = x[10001:][mask.to_numpy()]
                    out.loc[mask, "_".join([method, model, term])] = leave
                    rows.append(dict(season=year, method=method, games=n, reference=model,
                                     term=term, midpoint=a[-1, 0, j], control=a[i, 0, j],
                                     delta=x[0], lo=lo, hi=hi, negative=int((leave < 0).sum()),
                                     positive=int((leave > 0).sum()), omit_min=leave.min(),
                                     omit_max=leave.max(), superior=superior(hi, leave)))
    return pd.DataFrame(rows), out, pd.DataFrame(changes)


def analyze(package, repo=Path(".")):
    return summarize(m.book.cohort(package), repo)
