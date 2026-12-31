"""M8h. Fixed-denominator deletion diagnostics on M8g aggregates."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

PINS = {
    "effects": "32569b4a6c9e171f49e4a76c9763fea6fbc8b823cd0c3336c32635e32c764592",
    "omissions": "310c79ea84db5367cf2266afd0faf1822834e54b7ad04e9c3d3045a250cf9147",
    "profiles": "3ab9964bea7bc064a9ed7d71df7964a7876333128df5c02d6945d4f4b954d9be",
    "weeks": "3463ee93f6b6622ba9eee422bdf6b840816c689da27e934556fcd33544eb16bb",
}


def check(x, y):
    np.testing.assert_allclose(x, y, rtol=0, atol=1e-12, equal_nan=False)


def influence(nums, mass, freq):
    """Rows are weeks, columns form one disjoint partition of the numerator."""
    if (nums.shape[0] != len(mass) or freq.shape[1] != len(mass)
            or not all(np.isfinite(x).all() for x in (nums, mass, freq))
            or (mass < 0).any() or (freq < 0).any() or (nums[mass == 0] != 0).any()):
        raise ValueError("bad block")
    den = freq @ mass
    if (den <= 0).any():
        raise ValueError("unsupported draw")
    full = (freq @ nums.sum(axis=1)) / den
    contributions = (freq @ nums) / den[:, None]
    check(contributions.sum(axis=1), full)
    residual = full[:, None] - contributions
    for i in range(nums.shape[1]):
        check(residual[:, i], freq @ np.delete(nums, i, axis=1).sum(axis=1) / den)
    return full, contributions, residual


def analyze(repo=Path(".")):
    tables = {}
    for name, pin in PINS.items():
        path = repo / "docs/research/implementations" / f"2026-12-31-ncaabb-04-{name}.csv"
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError("M8g drift " + name)
        tables[name] = pd.read_csv(path, float_precision="round_trip")
    rng = np.random.default_rng(27052025)
    for _ in range(4):  # advance 2022 through 2025
        draws = rng.integers(21, size=(10000, 21))
    freq = np.vstack([np.ones(21), [np.bincount(d, minlength=21) for d in draws]])
    out = []
    for score in ("brier", "log"):
        h, w, old, om = [tables[k].loc[lambda x: x.score == score] for k in
                         ("profiles", "weeks", "effects", "omissions")]
        grid = pd.Index(w.week)
        mass = w.mass.to_numpy()
        keys = ["reduced", "start", "move"]
        groups = h.groupby(keys)
        ids = groups.games.sum()
        if (not grid.is_unique or len(grid) != 21 or (mass > 0).sum() != 10
                or len(ids) != 7 or ids.sum() != 1977 or not h.week.isin(grid).all()):
            raise ValueError("unexpected population")
        matrix = h.pivot_table(index="week", columns=keys, values="numerator",
                               aggfunc="sum").reindex(index=grid, columns=ids.index).fillna(0)
        total = w[["narrow", "additional", "outside"]].sum(axis=1).to_numpy()
        check(matrix.sum(axis=1), total)
        counts = h.groupby("week").games.sum().reindex(grid, fill_value=0)
        for unit, nums, meta in [
            ("week", np.diag(total), counts.reset_index()),
            ("profile", matrix.to_numpy(), ids.reset_index()),
        ]:
            full, c, left = influence(nums, mass, freq)
            check([full[0], *np.quantile(full[1:], [.025, .975])],
                  old.loc[old.term == "full", ["estimate", "low", "high"]].values[0])
            if unit == "week":
                meta["normalized"] = left[0] * mass.sum() / (mass.sum() - mass)
                check(meta.normalized, om.set_index("week").loc[grid, "full"])
            lo, hi = np.quantile(left[1:], [.025, .975], axis=0)
            rank = pd.Series(abs(c[0])).rank(ascending=False, method="min").astype(int)
            out.append(meta.assign(score=score, unit=unit, rank_abs=rank, full=full[0],
                                   contribution=c[0], remainder=left[0], low=lo, high=hi,
                                   reversal=left[0]*full[0] < 0))
    return pd.concat(out, ignore_index=True)
