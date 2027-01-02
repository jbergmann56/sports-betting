"""M6k. Separate smaller and larger deviations among M6j same-side changes."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_direction as prev

PINS = ("80d59919cd46f3fb748fdaf7aed228b1e4eaf0d2fdead427c6d9ba9673665097",
        "9591714999e5e9b7daa355dd4935992ecde5ec709a894adf4f4993c4203f70b3",
        "cd1de3a27cd59e14daa50629c194d5e366bac726ec1f76a32ca426b02b8b7274")
KEYS, TERMS, match, m = prev.KEYS, prev.TERMS, prev.match, prev.m


def masks(g):
    same = prev.classify(g).eq("same")
    # Compare probabilities directly on each side, without rounding at .5.
    toward = same & ((g.broader < g.v4) == (g.v4 > .5))
    return toward, same & ~toward


def support(g, book):
    for category, mask in zip(("toward", "away"), masks(g), strict=True):
        h = g[mask]
        row = dict(book=book, category=category, games=len(h), weeks=h.week.nunique(),
                   away_covers=int(h.y.sum()), correct=int(((h.v4-.5)*(h.y-.5) > 0).sum()))
        for col in ("v4", "broader"):
            conf = .5+(h[col]-.5).abs()
            row[col+"_confidence"] = conf.mean()
            row[col+"_brier"] = ((h[col]-h.y)**2).mean()
        yield row


def split(g, grid, mult):
    """Apply each subset of changes in isolation, retaining the entire book group."""
    pieces = []
    for mask in masks(g):
        selected = g.assign(broader=g.broader.where(mask, g.v4), changed=mask)
        pieces.append(prev.parts(selected, grid, mult)[1])
    toward, away = pieces
    match(toward+away, prev.parts(g, grid, mult)[1])
    return np.stack([toward, away, toward-away, toward+away])


def summarize(eq, repo=Path(".")):
    tables = prev.summarize(eq, repo)
    for tab, pin in zip(tables, PINS, strict=True):
        if sha256(tab.to_csv(index=False).encode()).hexdigest() != pin:
            raise ValueError("M6j mismatch")
    base = tables[0].query("category == 'same'").set_index(["method", "term"])
    deleted = tables[1].query("category == 'same'").set_index(["method", "week"])
    counts = tables[2].query("category == 'same' and season == 2023").set_index("book")
    g = m.checked(eq)
    if g.loc[g.season == 2022, "changed"].any():
        raise ValueError("unexpected 2022 change")
    h = g[g.season == 2023]
    grid = pd.DatetimeIndex(deleted.loc["fixed"].index)
    rng = np.random.default_rng(27052025)
    rng.integers(21, size=(10000, 21))  # Advance over the 2022 draws.
    years = pd.Series(np.repeat([2022, 2023], 21))
    mult = m.draw_weights(rng, years, 2023)
    dk = h.book.eq("draftkings")
    bov = h[h.book.eq("bovada")]
    rows, leaves, sizes = [], [], []
    for name, block in (("all", h), ("draftkings", h[dk]), ("other", h[~dk]), ("bovada", bov)):
        first, second = support(block, name)
        ref = counts.loc[name]
        match([first["games"], second["games"], first["correct"]+second["correct"]],
              [ref.nearer, ref.games-ref.nearer, ref.v4_correct])
        sizes.extend((first, second))
    fixed = sum(w*split(z, grid, mult) for w, z in zip(m.ws.WEIGHTS, (h[dk], h[~dk]), strict=True))
    single = split(bov, grid, mult)
    for method, a in (("fixed", fixed), ("bovada", single), ("bovada_minus_fixed", single-fixed)):
        for cat, block in zip(("toward", "away", "toward_minus_away", "same"), a, strict=True):
            omit = block[-21:]
            for week, vals in zip(grid, omit, strict=True):
                leaves.append(dict(method=method, category=cat, week=week.date(),
                                   **dict(zip(TERMS, vals, strict=True))))
            for term, x in zip(TERMS, block.T, strict=True):
                lo, hi = np.percentile(x[1:10001], [2.5, 97.5])
                leave = x[-21:]
                if cat == "same" and method != "bovada_minus_fixed":
                    r = base.loc[method, term]
                    match([x[0], lo, hi], [r.estimate, r.lo, r.hi])
                    match(leave, deleted.loc[method].loc[grid.date, term])
                rows.append(dict(method=method, category=cat, term=term, estimate=x[0],
                                 lo=lo, hi=hi, negative=int((leave < 0).sum()),
                                 positive=int((leave > 0).sum()), omit_min=leave.min(),
                                 omit_max=leave.max()))
    return pd.DataFrame(rows), pd.DataFrame(leaves), pd.DataFrame(sizes)


def analyze(package, repo=Path(".")):
    return summarize(m.book.cohort(package), repo)
