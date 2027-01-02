"""M6f. Symmetric attribution of within-week Brier changes on the M6e draws."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_broader as prev

match = prev.ws.match
KEYS = ("effects", "omissions")
PIN = ("b317a2efe064ec333703e6c3874b67c17b49a26833598250aca007c3f204c8aa",
       "3eedd3c7301825d418e4649b4994549acd6d68acc7093f6b067c89f039832a84",
       "97df1f461c349c60381dee8b2e1496b4e9f6a389e89b2e24dc91f6b731985a74")


def midpoint(s0, s1, r0, r1, y):
    """Hold outcome SD y fixed. Average the two orders of switching SD and r."""
    a = np.asarray([s0, s1, r0, r1, y])
    if (not np.isfinite(a).all() or np.any(a[[0, 1, 4]] <= 0)
            or np.any(np.abs(a[2:4]) > 1+1e-12)):
        raise ValueError("undefined within-week comparison")
    variance = (s1-s0)*(s1+s0)
    scale = -y*(s1-s0)*(r0+r1)
    correlation = -y*(r1-r0)*(s0+s1)
    dispersion = variance+scale
    return dict(variance=variance, scale_in_covariance=scale, dispersion=dispersion,
                correlation=correlation, dispersion_minus_correlation=dispersion-correlation,
                within=dispersion+correlation)


def attribute(pair):
    old, new = pair
    match(old[:, 3], new[:, 3])
    if np.any(pair[:, :, 2:4] <= 0):
        raise ValueError("zero or negative variance")
    s0, s1 = np.sqrt(pair[:, :, 2])
    y = np.sqrt(old[:, 3])
    r0, r1 = pair[:, :, 0]/(np.array([s0, s1])*y)
    result = midpoint(s0, s1, r0, r1, y)
    diff = new-old
    match(result["scale_in_covariance"]+result["correlation"], -2*diff[:, 0])
    match(result["within"], diff[:, 2]-2*diff[:, 0])
    result["weekly_means"] = diff[:, 4]+diff[:, 5]+diff[:, 9]-2*diff[:, 1]
    result["brier"] = result["within"]+result["weekly_means"]
    match(result["brier"], diff[:, 6])
    return result


def summarize(eq, repo=Path(".")):
    frames = prev.summarize(eq, repo)
    for table, digest in zip(frames, PIN, strict=True):
        if sha256(table.to_csv(index=False).encode()).hexdigest() != digest:
            raise ValueError("M6e reference mismatch")
    g = prev.checked(eq)
    out = frames[1][["season", "week", "equal_games"]].copy()
    rng = np.random.default_rng(27052025)
    annual = {}
    for year in (2022, 2023):
        grid = pd.to_datetime(out.loc[out.season == year, "week"])
        mult = prev.draw_weights(rng, out.season, year)
        h = g[g.season == year]
        dk = h.book.eq("draftkings")
        bov = h[h.book.eq("bovada")]
        for key, block in (("changed_games", h), ("bovada_changed", bov)):
            sizes = block.groupby("week").changed.sum().reindex(grid, fill_value=0)
            out.loc[out.season == year, key] = sizes.values
        fixed = sum(w*prev.parts(group, grid, mult)
                    for w, group in zip(prev.ws.WEIGHTS, (h[dk], h[~dk]), strict=True))
        for method, pair in (("fixed", fixed), ("bovada", prev.parts(bov, grid, mult))):
            annual[year, method] = attribute(pair)
    rows = []
    for method in ("fixed", "bovada"):
        for key, a in annual[2022, method].items():
            match(a, 0.)
            x = annual[2023, method][key]-a
            if len(x) != 10043 or not np.isfinite(x).all():
                raise ValueError("incomplete support")
            lo, hi = np.percentile(x[1:10001], [2.5, 97.5])
            leave = x[10001:]
            out[method+"_"+key] = leave
            if key == "brier":
                match(leave, frames[1][method+"_paired_gap"])
            if key == "within":
                match(leave, frames[1][method+"_paired_within_variance"]+
                      frames[1][method+"_paired_within_cost"])
            rows.append(dict(method=method, term=key, change=x[0], lo=lo, hi=hi,
                             negative=int((leave < 0).sum()), positive=int((leave > 0).sum()),
                             omit_min=leave.min(), omit_max=leave.max()))
    return pd.DataFrame(rows), out


def analyze(package, repo=Path(".")):
    return summarize(prev.book.cohort(package), repo)
