"""M8i. Remove each week/profile union at the original M7g weights."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_calendar_influence import PINS, check

FILES = {
    "04-profiles": PINS["profiles"],
    "04-weeks": PINS["weeks"],
    "05-profile": "17ca67d06af56d9f12e55a80c960b995c5653f16a9e6aa8a9b70bb9811b7c299",
    "05-week": "61e479cdabd68bb2889f2667d42fc4a13282f033a8b35e29525e9f7e09a66be7",
}


def remove(nums, counts, mass, freq, i, j):
    """Input rows represent calendar positions, columns represent profiles."""
    if (nums.shape != counts.shape or nums.shape[0] != len(mass)
            or freq.shape[1] != len(mass) or (mass < 0).any() or (freq < 0).any()
            or (counts < 0).any() or (counts != np.floor(counts)).any()
            or not all(np.isfinite(x).all() for x in (nums, counts, mass, freq))
            or np.any((counts == 0) & (nums != 0))
            or np.any((counts.sum(axis=1) > 0) != (mass > 0))):
        raise ValueError("invalid calendar")
    den = freq @ mass
    if np.any(den <= 0) or mass[i] <= 0 or not counts[:, j].sum():
        raise ValueError("no support")
    row = nums.sum(axis=1)
    full = (freq @ row) / den
    week = freq[:, i] * row[i] / den
    profile = (freq @ nums[:, j]) / den
    common = freq[:, i] * nums[i, j] / den
    left = full - week - profile + common
    complement = np.delete(nums, j, axis=1).sum(axis=1)
    complement[i] = 0.
    check(left, (freq @ complement) / den)
    n, k, overlap = counts[i].sum(), counts[:, j].sum(), counts[i, j]
    removed = n + k - overlap
    check(counts.sum() - removed, np.delete(np.delete(counts, i, axis=0), j, axis=1).sum())
    lo, hi = np.quantile(left[1:], [.025, .975])
    return dict(week_games=n, profile_games=k, overlap=overlap, removed=removed,
                remaining=counts.sum()-removed, full=full[0], week_term=week[0],
                profile_term=profile[0], intersection=common[0], remainder=left[0],
                change=left[0]-full[0], low=lo, high=hi, reversal=left[0]*full[0] < 0)


def analyze(repo=Path(".")):
    tables = []
    for name, digest in FILES.items():
        path = repo/"docs/research/implementations"/f"2026-12-31-ncaabb-{name}.csv"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("checkpoint drift " + name)
        tables.append(pd.read_csv(path, float_precision="round_trip"))
    rng = np.random.default_rng(27052025)
    for _ in range(4):
        draws = rng.integers(21, size=(10000, 21))
    freq = np.vstack([np.ones(21), [np.bincount(d, minlength=21) for d in draws]])
    keys = ["reduced", "start", "move"]
    result = []
    for score in ("brier", "log"):
        h, w, p, s = [t[t.score == score] for t in tables]
        grid = pd.Index(w.week)
        profiles = p.set_index(keys)
        weeks = s.set_index("week")
        mass = w.mass.to_numpy()
        if (not grid.is_unique or len(grid) != 21 or (mass > 0).sum() != 10
                or not profiles.index.is_unique or len(profiles) != 7
                or h.games.sum() != 1977 or not h.week.isin(grid).all()):
            raise ValueError("population")

        def matrix(field):
            return h.pivot_table(index="week", columns=keys, values=field, aggfunc="sum").reindex(
                index=grid, columns=profiles.index).fillna(0).to_numpy()

        nums, counts = matrix("numerator"), matrix("games")
        check(counts.sum(axis=0), profiles.games)
        check(counts.sum(axis=1), weeks.loc[grid, "games"])
        check(nums.sum(axis=1), w[["narrow", "additional", "outside"]].sum(axis=1))
        for i in np.flatnonzero(mass):
            for j, key in enumerate(profiles.index):
                r = remove(nums, counts.astype(int), mass, freq, i, j)
                check([r["week_term"], r["profile_term"], r["full"]],
                      [weeks.loc[grid[i], "contribution"], profiles.loc[key, "contribution"],
                       profiles.loc[key, "full"]])
                result.append(dict(score=score, week=grid[i], **dict(zip(keys, key)), **r))
    return pd.DataFrame(result)
