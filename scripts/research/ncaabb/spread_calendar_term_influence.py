"""M9g. Seasonal shift influence of a single calendar week, with weight accounting."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_attribution_shift as prior
from scripts.research.ncaabb.spread_calendar_brier_terms import check
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("summary", "weeks")
PINS = {
    "effects": "5587874d48c7a28f934073347cd7932548fa62d93b6aa99703243447af6fd944",
    "omissions": "3d9e62e3a6cc546f8161a00c7f9edede191a3545c0ca17604dae817d30075329",
}


def inputs(repo, kind):
    p = repo/f"docs/research/implementations/2027-01-01-ncaabb-03-{kind}.csv"
    require(sha256(p.read_bytes()).hexdigest() == PINS[kind], kind)
    current = pd.read_csv(p, parse_dates=["week"] if kind == "omissions" else [])
    earlier = prior.pinned(repo, "02-" + kind)
    common = earlier.score.eq("brier") & earlier.term.isin(prior.PREVIOUS)
    keys = ["base", "score", "term"]
    if kind == "omissions":
        keys += ["year", "week"]
    old = earlier[common].set_index(keys).sort_index()
    new = current[current.term.isin(prior.PREVIOUS)].set_index(keys).sort_index()
    pd.testing.assert_frame_equal(old, new, atol=1e-12, rtol=0)
    return pd.concat([current, earlier[~common]], ignore_index=True)


def split(mass, value, sign):
    """Return signed season estimate and changes to the shift upon deleting each week."""
    require(sign in (-1, 1) and mass.shape == value.shape and mass.ndim == 1
            and np.isfinite(value).all() and np.isfinite(mass).all()
            and (mass >= 0).all() and (mass > 0).sum() > 1, "unsupported season")
    w = mass / mass.sum()
    point = sign * (w @ value)
    removal = -sign * w * value
    redistribution = (point + removal) * w / (1 - w)
    check(-removal.sum(), point)
    check(removal + redistribution, w * (point - sign * value) / (1 - w))
    return point, w, removal, redistribution


def season(w, term, sign):
    def contrast(key):
        return (w[key + "_t"] - w[key + "_a"]).to_numpy()

    left, _, right = term.partition("_minus_")
    value = contrast(left)
    if right:
        value -= contrast(right)
    mass = (w.n_t * w.n_a / (w.n_t + w.n_a).clip(lower=1)).to_numpy()
    check(mass, w.mass)
    point, weight, removal, redistribution = split(mass, value, sign)
    return point, w[["year", "week", "n_t", "n_a"]].assign(
        weight=weight, removal=removal, redistribution=redistribution,
        change=removal + redistribution)


def rank_weeks(frame, point):
    x = frame.loc[frame.weight > 0].copy()
    x["omitted"] = point + x.change
    x["magnitude"] = x.change.abs()
    x = x.sort_values(["magnitude", "week"], ascending=[False, True])
    x["position"] = np.arange(1, len(x)+1)
    total = x.magnitude.sum()
    x["share"] = x.magnitude / total if total else np.nan
    return x.drop(columns="magnitude")


def analyze(repo=Path(".")):
    weeks = {"brier": prior.pinned(repo, "01-weeks"),
             "log": prior.shift.pinned(repo, "31-ncaabb-23-weeks", parse_dates=["week"])}
    keys = ["year", "week", "n_t", "n_a", "mass"]
    pd.testing.assert_frame_equal(weeks["brier"][keys], weeks["log"][keys])
    effects, audit = (inputs(repo, k) for k in prior.KEYS)
    rows, details = [], []
    for r in effects.itertuples():
        w = weeks[r.score]
        late, a = season(w[w.year == 2025], r.term, 1)
        early, b = season(w[w.year == r.base], r.term, -1)
        point = late + early
        check([late, -early, point], [r.later, r.earlier, r.shift])
        frame = pd.concat([a, b], ignore_index=True)
        old = audit[(audit.base == r.base) & (audit.score == r.score) &
                    (audit.term == r.term)].reset_index(drop=True)
        pd.testing.assert_frame_equal(frame[["year", "week"]], old[["year", "week"]])
        require(len(old) == 42 and (frame.weight.gt(0) == old.informative).all(), "grid")
        check(point + frame.change, old["shift"])
        ranked = rank_weeks(frame, point)
        same = (ranked.omitted * point > 0).sum()
        require(len(ranked) == r.informative and same + 42 - len(ranked) == r.same_sign,
                "sign or support drift")
        lead = ranked.iloc[0]
        key = dict(base=r.base, score=r.score, term=r.term)
        rows.append(dict(**key, shift=point, active=len(ranked), same=same,
                         minimum=ranked.omitted.min(), maximum=ranked.omitted.max(),
                         peak=lead.week, impact=lead.change, share=lead.share))
        details.append(ranked.assign(**key))
    return pd.DataFrame(rows), pd.concat(details, ignore_index=True)
