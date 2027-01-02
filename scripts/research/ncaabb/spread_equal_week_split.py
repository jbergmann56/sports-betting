"""M6c. Split forecast/cover covariance by calendar week within sportsbook group."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd

PREFIX = "docs/research/implementations/2026-12-28-ncaabb-22-"
HASHES = {
    "weekly": "0d7abf4b3eeb96a5000904c613564c9872d8022cdac467c6e8f6165c1dee60cd",
    "effects": "8bf5b710e7a964cb65ebbd2dd0fc68ff4460ee0b10b421f0997ba690e9d18da4",
    "omissions": "8bf8c37cd57ca33bba4b3d5366ae05b62e3a8a717b960bbc406ff146a53e5af3",
    "coverage": "892e25e90b980cea3c904b78c04f3ce5b9ae8ba7268aba4fb06deca15c14912c",
}
GROUPS = ("dk_equal", "other_equal")
WEIGHTS = (544/4123, 3579/4123)
TERMS = ("within_cost", "between_cost", "covariance_cost", "within_minus_between",
         "within_sd_p", "within_correlation", "within_variance", "between_variance",
         "variance", "mean_alignment", "gap")


def match(a, b):
    np.testing.assert_allclose(a, b, rtol=0, atol=1e-12, equal_nan=False)


def split(rows, multiplicity):
    """Input columns n, sum(x), sum(z), sum(xx), sum(xz), loss. x=p-.5, z=y-.5."""
    n, x, z, xx, xz, loss = rows.T
    if (not np.isfinite(rows).all() or np.any(n < 0) or np.any(rows[n == 0])
            or np.any(multiplicity < 0) or np.any(multiplicity @ n <= 0)):
        raise ValueError("invalid or unsupported calendar")
    match(xx + n/4 - 2*xz, loss)
    inv = np.divide(1., n, out=np.zeros(len(n)), where=n > 0)
    # A repeated week contributes its full mass on each draw.
    ww = np.column_stack([xz-x*z*inv, xx-x*x*inv, n/4-z*z*inv])
    sums = multiplicity @ np.column_stack([rows, ww])
    a, b, aa, ab, mse, wc, vp, vy = (sums[:, 1:]/sums[:, :1]).T
    if np.any(vp < -1e-12) or np.any(vy < -1e-12):
        raise ValueError("negative within variance")
    return np.column_stack([wc, ab-a*b-wc, vp, vy, aa-a*a-vp, -2*a*b,
                            mse-.25, ab-a*b, aa-a*a, a*a])


def metrics(parts):
    wc, bc, vp, vy, bv, mean, gap, cov, var, shift = parts.T
    match(wc+bc, cov)
    match(vp+bv, var)
    match(var+shift+mean-2*cov, gap)
    scale = np.sqrt(np.maximum(vp, 0)*np.maximum(vy, 0))
    corr = np.divide(wc, scale, out=np.full_like(wc, np.nan), where=scale > 1e-14)
    return np.column_stack([-2*wc, -2*bc, -2*cov, -2*(wc-bc),
                            np.sqrt(np.maximum(vp, 0)), corr, vp, bv, var, mean, gap])


def analyze(repo=Path("."), read=None):
    def load(key):
        path = PREFIX+key+".csv"
        raw = (read(path) if read else (repo/path).read_bytes()).replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != HASHES[key]:
            raise ValueError("opening file changed: "+key)
        return pd.read_csv(BytesIO(raw))

    weekly, effects, omitted, coverage = map(load, HASHES)
    calendar = omitted[["season", "week", "equal_games"]].copy()
    rng = np.random.default_rng(27052025)
    annual = {}
    for year in (2022, 2023):
        grid = calendar[calendar.season == year]
        ix = rng.integers(21, size=(10000, 21))
        counts = np.zeros((10000, 21), dtype=int)
        np.add.at(counts, (np.arange(10000)[:, None], ix), 1)
        remove = np.ones((42, 21))
        remove[calendar.season == year] -= np.eye(21)
        mult = np.vstack([np.ones(21), counts, remove])
        groups = {}
        for group in GROUPS:
            w = weekly[(weekly.season == year) & (weekly.group == group)]
            ref = coverage[(coverage.season == year) & (coverage.group == group)].iloc[0]
            if list(w.week) != list(grid.week) or not w.week.is_unique:
                raise ValueError("week mismatch")
            match([w.n.sum(), (w.n > 0).sum()], [ref.games, ref.active])
            arr = w[["n", "x", "y", "xx", "xy", "loss"]].to_numpy()
            groups[group] = split(arr, mult)
            match(groups[group][0, 7], ref['cov'])
        match(weekly[weekly.season == year].groupby("week").n.sum(), grid.equal_games)
        groups["fixed"] = sum(groups[k]*s for k, s in zip(GROUPS, WEIGHTS))
        annual[year] = {k: metrics(v) for k, v in groups.items()}

    results = []
    for group, weight in zip((*GROUPS, "fixed"), (*WEIGHTS, 1.)):
        a, b = (annual[year][group] for year in (2022, 2023))
        diff = b-a
        for j, name in enumerate(TERMS):
            row = dict(group=group, term=name, weight=weight)
            if not np.isfinite(diff[:, j]).all():
                raise ValueError("incomplete support for "+name)
            for key, v in (("baseline", a), ("later", b), ("change", diff)):
                row[key] = v[0, j]
                row[key+"_lo"], row[key+"_hi"] = np.percentile(v[1:10001, j], [2.5, 97.5])
            leave = diff[10001:, j]
            col = group+"_"+name
            calendar[col] = leave
            if col in omitted:
                ref = effects[(effects.group == group) & (effects.term == name)].iloc[0]
                for key in list(row)[3:]:
                    match(row[key]*weight, ref[key])
                match(leave*weight, omitted[col].to_numpy())
            results.append(dict(**row, positive=int((leave > 0).sum()),
                                negative=int((leave < 0).sum()), omit_min=leave.min(),
                                omit_max=leave.max()))
    return pd.DataFrame(results), calendar
