"""M8d. Sensitivity to fixed widths and half-width shifts on both axes."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_cell_loss as loss
from scripts.research.ncaabb import spread_calendar_cells as cells
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("coverage", "effects", "omissions", "cells")
REFERENCE = (.5, 0.)
GRIDS = (REFERENCE, (.25, 0.), (.25, .125), (.5, .25), (1., 0.), (1., .5))
PIN = "306867b3a7726215cf561504a67bf9a72280a7ef6ef9adc7980d153db602bde1"


def membership(frames):
    """Label identical retained sets within a season. Never add repeated samples."""
    groups = {frozenset(): 0}
    masks = {}
    for key, z in frames.items():
        require(z.index.is_unique, "duplicate game")
        ids = frozenset(z.index[z.weight > 0])
        masks[key] = (ids, groups.setdefault(ids, len(groups)))
    union = frozenset().union(*groups)
    return {key: dict(group=group, union=len(union), shared_reference=len(ids & masks[REFERENCE][0]))
            for key, (ids, group) in masks.items()}


def bounds(c, peers):
    for week, part in c.groupby("week"):
        d = cells.summarize(part)
        r = peers.loc[week]
        require((d["nt"], d["na"]) == (r.nt, r.na) and d["pairs"] <= r.pairs and
                d["kept_nt"] <= r.peer_t and d["kept_na"] <= r.peer_a, "peer bound")


def direct(z, grid, freq, score):
    """Independent cell means, pooled by cell mass within each calendar draw."""
    h = z[z.weight > 0]
    p, q = h.v4, h.broader
    delta = (q-p)*(p+q-2*h.y) if score == "brier" else np.log(
        p.where(h.y == 1, 1-p)/q.where(h.y == 1, 1-q))
    if h.empty:
        return np.full(len(freq), np.nan)
    group = h.assign(delta=delta).groupby(cells.BY+["reduced"]).delta
    n = group.size().unstack()
    d = group.mean().unstack()
    mass = 1/(1/n[True]+1/n[False])
    sums = pd.DataFrame(dict(num=mass*(d[True]-d[False]), den=mass))
    num, den = (freq@sums.groupby(level="week").sum().reindex(grid, fill_value=0).values).T
    return np.divide(num, den, out=np.full(len(freq), np.nan), where=den > 0)


def describe(v):
    if not np.isfinite(v[0]):
        require(np.isnan(v).all(), "partial missing sample")
        return dict(undefined_draws=10000, undefined_omissions=21, supported=False)
    return loss.fixed.f.stats(v)


def analyze(package, repo=Path(".")):
    root = repo/"docs/research/implementations"
    prior = root/"2026-12-31-ncaabb-00-effects.csv"
    peer = root/"2026-12-30-ncaabb-22-weeks.csv"
    require(sha256(prior.read_bytes()).hexdigest() == PIN and
            sha256(peer.read_bytes()).hexdigest() == cells.PIN, "input drift")
    old = pd.read_csv(prior).set_index(["year", "score", "term"])
    peers = pd.read_csv(peer, parse_dates=["week"]).set_index(["year", "width", "week"]).sort_index()
    coverage, estimates, omissions, tables = [], [], [], []
    for year, x, grid, freq, baseline in loss.cohort(package, repo):
        frames = {key: cells.assign(x, *key) for key in GRIDS}
        sets = membership(frames)
        reference = {}
        for key, z in frames.items():
            width, offset = key
            meta = dict(year=year, width=width, offset=offset)
            c = cells.tabulate(z)
            bounds(c, peers.loc[(year, width)])
            tables.append(c.assign(**meta))
            kept = z[z.weight > 0]
            coverage.append(dict(**meta, **sets[key], **cells.summarize(c),
                                 profiles=len(cells.profiles(z)), first=kept.game_date.min(),
                                 last=kept.game_date.max()))
            for score, ref in baseline.items():
                values, _ = loss.compare(z, grid, score, freq)
                np.testing.assert_allclose(values["full_contrast"], ref, atol=1e-12, rtol=0)
                contrast = values["cells_contrast"]
                np.testing.assert_allclose(contrast, direct(z, grid, freq, score), atol=1e-12, rtol=0)
                if key == REFERENCE:
                    reference[score] = contrast
                    for term, v in values.items():
                        for field, value in describe(v).items():
                            np.testing.assert_allclose(value, old.loc[(year, score, term), field],
                                                       rtol=0, atol=1e-12)
                terms = {k: v for k, v in values.items() if k.endswith("_contrast") or
                         k in ("cells_delta_t", "cells_delta_a")}
                terms["vs_midnight"] = contrast-reference[score]
                for term, v in terms.items():
                    estimates.append(dict(**meta, score=score, term=term, **describe(v)))
                omissions.append(pd.DataFrame({k: v[-21:] for k, v in terms.items()}).assign(
                    **meta, score=score, week=grid))
    return (pd.DataFrame(coverage), pd.DataFrame(estimates), pd.concat(omissions, ignore_index=True),
            pd.concat(tables, ignore_index=True))
