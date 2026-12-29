"""M6i. Paired shrinkage paths for broader segments and archived V4."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_attribution as attr
from scripts.research.ncaabb import spread_equal_path as prev

m, match = prev.m, prev.match
KEYS = prev.KEYS
PINS = ("e8baeaea2ead7857e1b6cee5c86bfffdce45908005e9194b7ee4942395783aa4",
        "ebfbd7663588e8d9e0d50bbd986f0b4928fe0b21b83b04d25868317aa9133fb3")


def paired(g, grid, mult):
    """Check the direct path against M6e's separate weekly moments on every draw."""
    base, broad = (prev.paths(g.assign(v4=g[col]), grid, mult) for col in ("v4", "broader"))
    moments = m.parts(g, grid, mult)
    for curve, raw in zip((base, broad), moments, strict=True):
        match(curve[:, 1], -2*raw[:, 0])
        match(curve[:, 2], raw[:, 5]-2*raw[:, 1])
        match(curve[:, 3], raw[:, 2]+raw[:, 4]+raw[:, 9])
        match(curve[:, 6], raw[:, 6])
    # M6f attribution requires positive variances, so run after pooling the groups.
    return np.stack([broad, broad-base]), moments


def check_contrast(curves, moments):
    attribution = attr.attribute(moments)
    diff = curves[1]
    match(diff[:, 6], attribution["brier"])
    match(diff[:, 1], attribution["scale_in_covariance"]+attribution["correlation"])
    match(diff[:, 1]+attribution["variance"], attribution["within"])
    match(diff[:, 2]+diff[:, 3]-attribution["variance"], attribution["weekly_means"])


def summarize(eq, repo=Path(".")):
    tables = prev.summarize(eq, repo)
    for tab, pin in zip(tables, PINS, strict=True):
        if sha256(tab.to_csv(index=False).encode()).hexdigest() != pin:
            raise ValueError("M6h mismatch")
    out = tables[1][["season", "week", "equal_games", "bovada_games"]].copy()
    columns = ["_".join((method, model, period, term))
               for method in ("fixed", "bovada", "bovada_minus_fixed")
               for model in ("broader", "paired") for period in ("annual", "change")
               for term in prev.TERMS]
    out = out.reindex(columns=[*out.columns, *columns])
    rng = np.random.default_rng(27052025)
    g = m.checked(eq)
    first, rows = {}, []
    for year in (2022, 2023):
        mask = out.season.eq(year).to_numpy()
        grid = pd.to_datetime(out.loc[mask, "week"])
        mult = m.draw_weights(rng, out.season, year)
        h = g[g.season == year]
        dk = h.book.eq("draftkings")
        parts = [paired(z, grid, mult) for z in (h[dk], h[~dk])]
        fixed, fm = (sum(w*v for w, v in zip(m.ws.WEIGHTS, pair, strict=True))
                     for pair in zip(*parts, strict=True))
        bov, bm = paired(h[h.book.eq("bovada")], grid, mult)
        check_contrast(fixed, fm)
        check_contrast(bov, bm)
        for method, values in (("fixed", fixed), ("bovada", bov), ("bovada_minus_fixed", bov-fixed)):
            if year == 2022:
                match(values[1], 0.)
            for model, arr in zip(("broader", "paired"), values, strict=True):
                key = method+"_"+model
                prev.describe(rows, out, str(year), key, arr, mask)
                if year == 2022:
                    first[key] = arr
                else:
                    prev.describe(rows, out, "change", key, arr-first[key], np.ones(len(out), bool))
    if out.isna().any().any():
        raise ValueError("missing omissions")
    return pd.DataFrame(rows), out


def analyze(package, repo=Path(".")):
    return summarize(m.book.cohort(package), repo)
