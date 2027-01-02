"""M5d.7. Standardize book and price symmetry jointly on the 03:00 population."""
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_book_validation as bv
from scripts.research.ncaabb import spread_calendar_validation as cv
from scripts.research.ncaabb import spread_disjoint_market as dm
from scripts.research.ncaabb.spread_price_mix import require

KEYS = ("effects", "omissions", "weekly", "coverage")
GROUPS = ("dk_equal", "dk_unequal", "other_equal", "other_unequal")
COUNTS = np.array([544, 346, 3579, 704])
WEIGHTS = COUNTS / COUNTS.sum()
TERMS = ("v4", "market", "gap")


def cells(w):
    """Recover weekly sums. Equal opposing prices give exactly .25 market loss."""
    n = w.equal_games.to_numpy()
    require(((n >= 0) & (n <= w.games)).all(), "invalid price counts")
    eq = np.column_stack([n, n*.25+w.equal_part, n*.25, w.equal_part])
    other = w[["games", "v4", "market", "gap"]].to_numpy()-eq
    cv.match(other[:, 3], w.unequal_part)
    for a in (eq, other):
        cv.match(a[a[:, 0] == 0, 1:], 0)
        a[a[:, 0] == 0, 1:] = 0
    return eq, other


def standardize(totals):
    n = totals[:, :, :1]
    require(np.isfinite(totals).all() and (n > 0).all(), "unsupported cell, draw or deletion")
    means = totals[:, :, 1:]/n
    observed = totals[:, :, 1:].sum(axis=1)/n.sum(axis=1)
    fixed = (means*WEIGHTS[None, :, None]).sum(axis=1)
    cv.match(fixed[:, 0]-fixed[:, 1], fixed[:, 2])
    return observed, fixed, means


def summarize(prior):
    effects, omissions, weeks, coverage = prior
    rng = np.random.default_rng(27052025)
    out = omissions[["season", "week", "all_books"]].copy()
    tables, support, annual = [], [], {}
    for year in (2022, 2023):
        grid = out.loc[out.season == year, "week"]
        parts = []
        for sample in ("draftkings", "other"):
            w = weeks[(weeks.season == year) & (weeks["sample"] == sample)]
            require(len(w) == 21 and np.array_equal(w.week, grid), "week order")
            parts.extend(cells(w))
        data = np.stack(parts, axis=1)
        cv.match(data[:, :, 0].sum(axis=1), out.loc[out.season == year, "all_books"])
        ix = rng.integers(21, size=(10000, 21))
        full = data.sum(axis=0)
        totals = np.concatenate([full[None], data[ix].sum(axis=1), full-data])
        observed, fixed, means = standardize(totals)
        annual[year] = dict(observed=observed, fixed=fixed, paired_shift=fixed-observed)
        for j, group in enumerate(GROUPS):
            counts = totals[:, j, 0]
            sample = "draftkings" if j < 2 else "other"
            price = "equal" if j % 2 == 0 else "unequal"
            src = coverage[(coverage.season == year) & (coverage["sample"] == sample)
                           & (coverage.prices == price)]
            cv.match(src[["games", *TERMS]].to_numpy(), np.r_[counts[0], means[0, j]])
            tables.append(pd.DataFrame(data[:, j], columns=["games", *TERMS]).assign(
                week=grid.to_numpy(), season=year, group=group))
            share = counts[0]/full[:, 0].sum()
            support.append(dict(season=year, group=group, games=int(counts[0]),
                                active=(data[:, j, 0] > 0).sum(), min_draw=int(counts[1:10001].min()),
                                unsupported=(counts[1:10001] == 0).sum(),
                                min_omission=int(counts[10001:].min()), observed_share=share,
                                fixed_share=WEIGHTS[j], multiplier=WEIGHTS[j]/share,
                                v4=means[0, j, 0], market=means[0, j, 1], gap=means[0, j, 2],
                                fixed_contribution=WEIGHTS[j]*means[0, j, 2]))
            annual[year][group] = means[:, j]
    rows = []
    audit = pd.DataFrame(support)
    cv.match(audit.groupby("group").games.sum().loc[list(GROUPS)], COUNTS)
    for method, a in annual[2022].items():
        b = annual[2023][method]
        change = bv.contrast(a, b)
        for j, term in enumerate(TERMS):
            row = dict(method=method, term=term)
            for name, mat in [("baseline", a), ("later", b), ("change", change)]:
                row[name], row[name+"_lo"], row[name+"_hi"] = bv.estimates(mat[:, j])
            omit = change[10001:, j]
            if method == "observed":
                ref = effects[(effects["sample"] == "all_books") & (effects.term == term)]
                cv.match(ref[["change", "change_lo", "change_hi"]].to_numpy(),
                         bv.estimates(change[:, j]))
                cv.match(omissions["all_books_"+term], omit)
            out[method+"_"+term] = omit
            rows.append(dict(**row, positive=(omit > 0).sum(), negative=(omit < 0).sum(),
                             omit_min=omit.min(), omit_max=omit.max()))
        out[method+"_later_gap"] = np.r_[np.repeat(b[0, 2], 21), b[10001:, 2]]
    return pd.DataFrame(rows), out, pd.concat(tables, ignore_index=True), audit


def analyze(package, repo=Path(".")):
    prior = dm.analyze(package, repo)
    for key, frame in zip(dm.KEYS, prior, strict=True):
        path = repo/"docs/research/implementations"/f"2026-12-28-ncaabb-03-{key}.csv"
        require(path.read_bytes() == frame.to_csv(index=False).encode(), "03:00 checkpoint")
    return summarize(prior)
