"""M8f. Compare same-week and different-week forecast support without outcomes."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist

from scripts.research.ncaabb import spread_calendar_cell_loss as loss
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("coverage", "profiles", "combinations")
PIN = "10290544934dd2db9c30aa9ce2fde086c288b656d679e4851da10b8c4fee8352"
WIDTHS = (.25, .5, 1.)
AXES = ["start", "move"]


def profile_table(z):
    require(z.index.is_unique and z.week.notna().all() and z.reduced.dtype == bool and
            z.reduced.nunique() == 2 and z[AXES].ge(0).all().all() and
            z[AXES].le(50).all().all(), "invalid forecast cohort")
    # Consistent with M8b. Verify all eligibility decisions against unrounded games below.
    x = z[["week", "reduced", *AXES]].round(9)
    n = x.groupby(["reduced", *AXES, "week"]).size().unstack(fill_value=0)
    t, a = n.loc[True], n.loc[False]
    within = t.values @ a.values.T
    total = np.outer(t.sum(axis=1), a.sum(axis=1))
    pairs = t.reset_index()[AXES].merge(a.reset_index()[AXES], how="cross", suffixes=("_t", "_a"))
    pairs["within"] = within.ravel()
    pairs["between"] = (total-within).ravel()
    for k in AXES:
        pairs[k+"_gap"] = abs(pairs[k+"_t"]-pairs[k+"_a"])
    pairs["joint_gap"] = pairs[["start_gap", "move_gap"]].max(axis=1)
    profiles = pd.DataFrame(dict(games=n.sum(axis=1), weeks=(n > 0).sum(axis=1))).reset_index()
    return profiles, pairs


def coverage(z):
    profiles, pairs = profile_table(z)
    t, a = z[z.reduced], z[~z.reduced]
    same = np.equal.outer(t.week.to_numpy(), a.week.to_numpy())
    require(same.any() and (~same).any(), "both week scopes required")
    s, d = (cdist(t[[k]], a[[k]]) for k in AXES)
    joint = np.maximum(s, d)
    rows = []
    for width in WIDTHS:
        start, move = s <= width+1e-12, d <= width+1e-12
        masks = {}
        for scope, mask in (("within", same), ("between", ~same)):
            hit = start & move & mask
            masks[scope] = np.r_[hit.any(axis=1), hit.any(axis=0)]
            active = pairs[scope] > 0
            near = pairs.joint_gap <= width+1e-12
            require(pairs.loc[near, scope].sum() == hit.sum() and
                    pairs[scope].sum() == mask.sum() and
                    abs(pairs.loc[active, "joint_gap"].min()-joint[mask].min()) < 1.1e-9,
                    "profile aggregation changes coverage")
            rows.append(dict(width=width, scope=scope, games=len(z), possible=int(mask.sum()),
                             start_only=int((mask & start & ~move).sum()),
                             move_only=int((mask & move & ~start).sum()), both=int(hit.sum()),
                             neither=int((mask & ~start & ~move).sum()), closest=joint[mask].min(),
                             peers=int(masks[scope].sum()), profile_pairs=int(active.sum()),
                             matching_profiles=int((active & near).sum())))
        for row in rows[-2:]:
            row["new_between"] = int((masks["between"] & ~masks["within"]).sum())
            row["unique_total"] = int((masks["between"] | masks["within"]).sum())
    return pd.DataFrame(rows), profiles, pairs


def analyze(package, repo=Path(".")):
    path = repo/"docs/research/implementations/2026-12-31-ncaabb-02-summary.csv"
    require(sha256(path.read_bytes()).hexdigest() == PIN, "M8e reference")
    prior = pd.read_csv(path).set_index(["year", "width"])
    results = [[] for _ in KEYS]
    for year, z, _, _, _ in loss.cohort(package, repo):
        tables = coverage(z[["week", "reduced", *AXES]])
        for row in tables[0].query("scope == 'within'").itertuples():
            old = prior.loc[year, row.width]
            for col in ("games", "possible", "start_only", "move_only", "both",
                        "neither", "closest", "peers"):
                np.testing.assert_allclose(getattr(row, col), old[col], rtol=0, atol=1e-12)
        for out, table in zip(results, tables):
            out.append(table.assign(year=year))
    return tuple(pd.concat(out, ignore_index=True) for out in results)
