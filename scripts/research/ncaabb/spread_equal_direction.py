"""M6j. Attribute broader minus V4 changes to side crossings and confidence moves."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_broad_path as prev

m, match = prev.m, prev.match
PINS = ("8ac6e6d308ed8d788388b7fa4d424a60ad1ed4bab016ac110457216d59df26b9",
        "f82aa7191d650ab02622f90830c1e0618322d88aa09e8f82df677e73db671768")
KEYS = ("effects", "omissions", "support")
CATEGORIES = ("cross", "same", "tie", "unchanged")
TERMS = ("linear", "within", "week_product", "quadratic", "brier_full", "log_full")


def classify(g):
    p, q = g.v4, g.broader
    if (not g.index.is_unique or not g.y.isin([0, 1]).all()
            or not ((p > 0) & (p < 1) & (q > 0) & (q < 1)).all()):
        raise ValueError("invalid game or forecast")
    labels = np.select([p == q, (p == .5) | (q == .5), (p > .5) != (q > .5)],
                       ["unchanged", "tie", "cross"], default="same")
    return pd.Series(labels, index=g.index)


def support(g, year, book):
    categories = classify(g)
    for key in CATEGORIES:
        a = g[categories == key]
        row = dict(season=year, book=book, category=key, games=len(a),
                   weeks=a.week.nunique(), covers=int(a.y.sum()),
                   nearer=int(((a.broader-.5).abs() < (a.v4-.5).abs()).sum()))
        for model in ("v4", "broader"):
            p = a[model]
            row[model+"_correct"] = int(((p-.5)*(a.y-.5) > 0).sum())
            row[model+"_ties"] = int((p == .5).sum())
            row[model+"_away"] = int((p > .5).sum())
        yield row


def parts(g, grid, mult):
    """A category contributes zero if absent. Always use whole book-week means."""
    labels = classify(g)
    p, q, y = g.v4, g.broader, g.y
    mean = y.groupby(g.week).transform("mean")
    shift = q-p
    terms = pd.DataFrame(dict(linear=-2*shift*(y-.5), within=-2*shift*(y-mean),
                              week_product=-2*shift*(mean-.5), quadratic=shift*(q+p-1),
                              brier_full=(q-y)**2-(p-y)**2,
                              log_full=np.log(np.where(y, p/q, (1-p)/(1-q)))))
    counts = g.groupby("week").size().reindex(grid, fill_value=0)
    n = mult @ counts.to_numpy()
    if not grid.is_unique or counts.sum() != len(g) or (n <= 0).any():
        raise ValueError("missing week support")
    result = []
    for cat in CATEGORIES:
        sums = terms[labels == cat].groupby(g.week).sum().reindex(grid, fill_value=0)
        result.append((mult @ sums.to_numpy())/n[:, None])
    result = np.stack(result)
    match(result[:, :, 0], result[:, :, 1]+result[:, :, 2])
    match(result[:, :, 4], result[:, :, 0]+result[:, :, 3])
    match(result[-1], 0.)
    ref = prev.paired(g, grid, mult)[0][1]
    match(result.sum(axis=0), ref[:, [prev.prev.TERMS.index(t) for t in TERMS]])
    return result


def summarize(eq, repo=Path(".")):
    tables = prev.summarize(eq, repo)
    for tab, pin in zip(tables, PINS, strict=True):
        if sha256(tab.to_csv(index=False).encode()).hexdigest() != pin:
            raise ValueError("M6i reference mismatch")
    ref = tables[0].set_index(["period", "method", "term"])
    omitted = tables[1]
    g = m.checked(eq)
    rng = np.random.default_rng(27052025)
    rows, counts, leaves = [], [], []
    for year in (2022, 2023):
        mask = omitted.season.eq(year).to_numpy()
        grid = pd.to_datetime(omitted.loc[mask, "week"])
        mult = m.draw_weights(rng, omitted.season, year)
        h = g[g.season == year]
        dk = h.book.eq("draftkings")
        bov = h[h.book.eq("bovada")]
        for book, block in (("all", h), ("draftkings", h[dk]), ("other", h[~dk]), ("bovada", bov)):
            counts.extend(support(block, year, book))
        fixed = sum(w*parts(z, grid, mult) for w, z in zip(m.ws.WEIGHTS, (h[dk], h[~dk]), strict=True))
        for method, a in (("fixed", fixed), ("bovada", parts(bov, grid, mult))):
            if year == 2022:
                match(a, 0.)
            blocks = [*a, a[0]-a[1], a.sum(axis=0)]
            for cat, block in zip((*CATEGORIES, "cross_minus_same", "total"), blocks, strict=True):
                for term, x in zip(TERMS, block.T, strict=True):
                    lo, hi = np.percentile(x[1:10001], [2.5, 97.5])
                    leave = x[10001:][mask]
                    if cat == "total":
                        r = ref.loc[str(year), method+"_paired", term]
                        match([x[0], lo, hi], [r.estimate, r.lo, r.hi])
                        match(leave, omitted.loc[mask, method+"_paired_annual_"+term])
                        match(x[10001:], omitted[method+"_paired_change_"+term] if year == 2023 else 0.)
                    if year == 2023:
                        rows.append(dict(method=method, category=cat, term=term, estimate=x[0],
                                         lo=lo, hi=hi, negative=int((leave < 0).sum()),
                                         positive=int((leave > 0).sum()), omit_min=leave.min(),
                                         omit_max=leave.max()))
                if year == 2023:
                    for week, vals in zip(grid, block[10001:][mask], strict=True):
                        leaves.append(dict(method=method, category=cat, week=week.date(),
                                           **dict(zip(TERMS, vals, strict=True))))
    return pd.DataFrame(rows), pd.DataFrame(leaves), pd.DataFrame(counts)


def analyze(package, repo=Path(".")):
    return summarize(m.book.cohort(package), repo)
