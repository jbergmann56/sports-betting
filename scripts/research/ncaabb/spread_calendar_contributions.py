"""M8g. Attribute M7g by disjoint retained sets before restandardizing."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_cell_loss as loss
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "omissions", "profiles", "weeks")
PARTS = ("narrow", "additional", "outside")
PIN = "1d92abab703daf664b61d07f6dd1d71471de81f27db9c594b0fc8a9349c01dc0"


def partition(narrow, wide):
    require(narrow.index.equals(wide.index) and narrow.index.is_unique and
            narrow.dtype == wide.dtype == bool and not (narrow & ~wide).any(), "non-nested")
    return np.select([narrow, wide], PARTS[:2], default=PARTS[2])


def aggregate(z, score):
    require(score in ("brier", "log") and z.index.is_unique and z.week.notna().all()
            and z.y.isin([0, 1]).all() and z.reduced.dtype == bool and
            z.part.isin(PARTS).all(), "games")
    p, q = z.v4, z.broader
    require(((p > 0) & (p < 1) & (q > 0) & (q < 1)).all(), "probabilities")
    delta = (q-z.y)**2-(p-z.y)**2 if score == "brier" else (
        np.log(p.where(z.y == 1, 1-p))-np.log(q.where(z.y == 1, 1-q)))
    group = z.groupby("week").reduced
    t, n = group.transform("sum"), group.transform("size")
    require(((t > 0) & (t < n)).all(), "missing direction")
    signed = np.where(z.reduced, n-t, -t)/n
    h = z.assign(numerator=signed*delta, weight=abs(signed), delta=delta,
                 start=z.start.round(9), move=z.move.round(9))
    return h.groupby(["week", "part", "reduced", "start", "move"], as_index=False).agg(
        games=("y", "size"), weight=("weight", "sum"), numerator=("numerator", "sum"),
        loss_change_sum=("delta", "sum"))


def weekly(h, grid):
    require(grid.is_unique and h.week.isin(grid).all(), "calendar")
    masses = h.groupby(["week", "reduced"]).weight.sum().unstack().reindex(grid, fill_value=0)
    np.testing.assert_allclose(masses[True], masses[False], atol=1e-12, rtol=0)
    out = h.groupby(["week", "part"]).numerator.sum().unstack(fill_value=0).reindex(
        index=grid, columns=PARTS, fill_value=0)
    out["mass"] = masses[True]
    return out


def ratios(w, freq):
    den = freq@w.mass.to_numpy()
    require(np.isfinite(den).all() and (den > 0).all(), "empty draw")
    return {k: (freq@w[k].to_numpy())/den for k in PARTS}


def check(x, y):
    np.testing.assert_allclose(x, y, rtol=0, atol=1e-12, equal_nan=False)


def analyze(package, repo=Path(".")):
    path = repo/"docs/research/implementations/2026-12-31-ncaabb-01-effects.csv"
    require(sha256(path.read_bytes()).hexdigest() == PIN, "M8d drift")
    old = pd.read_csv(path).query("year == 2025 and offset == 0").set_index(["width", "score", "term"])
    effects, omissions, profiles, weeks = [], [], [], []
    for year, z, grid, freq, ref in loss.cohort(package, repo):
        if year != 2025:
            continue
        samples = {width: loss.cells.assign(z, width) for width in (.25, .5)}
        z = z.assign(part=partition(samples[.25].weight > 0, samples[.5].weight > 0))
        require(z.part.value_counts().to_dict() == dict(zip(PARTS, [998, 142, 837])), "counts")
        for score, baseline in ref.items():
            h = aggregate(z, score)
            w = weekly(h, grid)
            profiles.append(h.assign(score=score))
            weeks.append(w.rename_axis("week").reset_index().assign(score=score))
            v = ratios(w, freq)
            v["full"] = sum(v.values())
            check(v["full"], baseline)
            for width, sample in samples.items():
                suffix = str(int((sample.weight > 0).sum()))
                keep = v["narrow"] + (v["additional"] if width == .5 else 0.)
                drop = v["outside"] + (v["additional"] if width == .25 else 0.)
                change, _ = loss.compare(sample, grid, score, freq)
                selected = change["cells_contrast"]
                check(keep+drop, baseline)
                check(change["full_contrast"], baseline)
                check(change["weighting_contrast"], 0.)
                for k in ("full_contrast", "cells_contrast", "restriction_contrast"):
                    for field, value in loss.fixed.f.stats(change[k]).items():
                        check(value, old.loc[(width, score, k), field])
                # Independently recompute conditional means with retained weekly counts.
                kept = z.loc[sample.weight > 0]
                p, q = kept.v4, kept.broader
                d = (q-p)*(q+p-2*kept.y) if score == "brier" else np.log(
                    p.where(kept.y == 1, 1-p)/q.where(kept.y == 1, 1-q))
                by = d.groupby([kept.week, kept.reduced])
                sizes, means = by.size().unstack(), by.mean().unstack()
                mass = 1/(1/sizes[True]+1/sizes[False])
                numer = mass*(means[True]-means[False])
                check(selected, (freq@numer.reindex(grid, fill_value=0).values) /
                      (freq@mass.reindex(grid, fill_value=0).values))
                reweight = selected-keep
                net = selected-baseline
                check(reweight-drop, net)
                for name, a in dict(kept=keep, excluded=drop, reweight=reweight,
                                    selected=selected, net=net).items():
                    v[name+"_"+suffix] = a
            for term, a in v.items():
                effects.append(dict(score=score, term=term, **loss.fixed.f.stats(a)))
            omissions.append(pd.DataFrame({k: a[-21:] for k, a in v.items()}).assign(
                week=grid, score=score))
    return (pd.DataFrame(effects), pd.concat(omissions, ignore_index=True),
            pd.concat(profiles, ignore_index=True), pd.concat(weeks, ignore_index=True))
