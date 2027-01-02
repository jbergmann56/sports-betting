"""M6h. Analyze the full segment from constant 50% to archived V4 without tuning."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_midpoint as prev

m, match = prev.m, prev.match
KEYS = ("effects", "omissions")
PINS = ("af49eaae3488e785aba71e27bec7e5b4c1af3b49b8deef80cd24732c96f01c2b",
        "f14217fda5382a6a516f4f7801aef55463eaac86f00d8d554239ba3b106c98d9",
        "fbe1ef3fcc011930823b01a6661862f5c6bb0bc59d5cafb57b7c984b7a7901db")
TERMS = ("linear", "within", "week_product", "quadratic", "log_slope",
         "brier_half", "brier_full", "log_half", "log_full")


def paths(g, grid, mult):
    """Weekly sums give the derivative at zero and the loss excess at both anchors."""
    if (not g.y.isin([0, 1]).all() or not g.v4.between(0, 1, inclusive="neither").all()
            or not g.index.is_unique or not grid.is_unique):
        raise ValueError("invalid path data")
    x, z = g.v4-.5, g.y-.5
    a, b = (v.groupby(g.week).transform("mean") for v in (x, z))
    u = 2*(2*g.y-1)*x
    data = pd.DataFrame(dict(n=1, linear=-2*x*z, within=-2*(x-a)*(z-b),
                             week_product=-2*a*b, quadratic=x*x, log_slope=-u,
                             brier_half=(x/2-z)**2-.25, brier_full=(x-z)**2-.25,
                             log_half=-np.log1p(u/2), log_full=-np.log1p(u)))
    weeks = data.groupby(g.week).sum().reindex(grid, fill_value=0)
    match(weeks.n.sum(), len(g))
    totals = mult @ weeks.to_numpy()
    if not np.isfinite(totals).all() or (totals[:, 0] <= 0).any():
        raise ValueError("unsupported resample")
    values = totals[:, 1:]/totals[:, :1]
    l1, inner, means, q, slope, half, full, loghalf, logfull = values.T
    match(l1, inner+means)
    match(slope, 2*l1)
    match(half, l1/2+q/4)
    match(full, l1+q)
    if (slope/2 > loghalf+1e-12).any() or (loghalf > logfull/2+1e-12).any():
        raise ValueError("convexity failure")
    return values


def describe(rows, out, year, method, matrix, mask):
    for term, v in zip(TERMS, matrix.T, strict=True):
        leave = v[10001:][mask]
        label = "change" if year == "change" else "annual"
        out.loc[mask, method+"_"+label+"_"+term] = leave
        lo, hi = np.percentile(v[1:10001], [2.5, 97.5])
        rows.append(dict(period=year, method=method, term=term, estimate=v[0],
                         lo=lo, hi=hi, negative=int((leave < 0).sum()),
                         positive=int((leave > 0).sum()), omit_min=leave.min(),
                         omit_max=leave.max()))


def summarize(eq, repo=Path(".")):
    tables = prev.summarize(eq, repo)
    for t, pin in zip(tables, PINS, strict=True):
        if sha256(t.to_csv(index=False).encode()).hexdigest() != pin:
            raise ValueError("M6g reference mismatch")
    ref = tables[0].set_index(["season", "method", "reference", "term"])
    omitted = tables[1]
    out = omitted[["season", "week", "equal_games", "bovada_games"]].copy()
    rng = np.random.default_rng(27052025)
    rows, first = [], {}
    for year in (2022, 2023):
        mask = out.season.eq(year).to_numpy()
        grid = pd.to_datetime(out.loc[mask, "week"])
        mult = m.draw_weights(rng, out.season, year)
        h = eq[eq.season == year]
        dk = h.book.eq("draftkings")
        fixed = sum(w*paths(z, grid, mult)
                    for w, z in zip(m.ws.WEIGHTS, (h[dk], h[~dk]), strict=True))
        bov = paths(h[h.book.eq("bovada")], grid, mult)
        for name, a in (("fixed", fixed), ("bovada", bov), ("bovada_minus_fixed", bov-fixed)):
            if name != "bovada_minus_fixed":
                for j, term, const in ((5, "brier", .25), (7, "logloss", np.log(2))):
                    for i, model in enumerate(("constant", "v4")):
                        r = ref.loc[(year, name, model, term)]
                        est = a[:, j]-i*a[:, j+1]
                        match([const+i*a[0, j+1], const+a[0, j], est[0],
                               *np.percentile(est[1:10001], [2.5, 97.5])],
                              [r.control, r.midpoint, r.delta, r.lo, r.hi])
                        match(est[10001:][mask], omitted.loc[mask, name+"_"+model+"_"+term])
            describe(rows, out, str(year), name, a, mask)
            if year == 2022:
                first[name] = a
            else:
                describe(rows, out, "change", name, a-first[name], np.ones(len(out), bool))
    return pd.DataFrame(rows), out


def analyze(package, repo=Path(".")):
    return summarize(m.book.cohort(package), repo)
