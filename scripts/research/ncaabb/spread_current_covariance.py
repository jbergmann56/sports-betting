"""M4e. Split the current-phase Brier covariance term by week and price."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_current_components as m4d
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import WEIGHTS, require

PINS = {
    "effects": "70daee89c9a44bbf3ee385937dbb382bd9c0ec568845d3948de4d279e97abf06",
    "omissions": "c7d66e2630dc7f212abe1e5b0d46003f6142155740452ea43234a3c65901656e",
    "weekly": "cb8735f8d9299e808e99151efa1b23ac01d17a8d6fcf4c5b522ae89185f6f861",
}
TERMS = ["total", "within", "between"]


def split(table, draws):
    require(table.week.is_monotonic_increasing and table.equal.tolist() == [True, False]*21
            and table.week.nunique() == 21 and not table.duplicated(["week", "equal"]).any(),
            "calendar grid")
    n, p, y, py = table[["games", "p", "y", "py"]].to_numpy().T
    require((n >= 0).all() and (n == np.floor(n)).all(), "counts")
    # Empty cells have zero mass. Singleton cells have no within-cell covariance.
    product = np.divide(p*y, n, out=np.zeros_like(p, dtype=float), where=n > 0)
    centered = py-product
    match(centered[n <= 1], 0)
    weekly = table[["season", "week", "equal", "games"]].assign(
        within_sum=-2*centered, mean_product_sum=product)
    values = np.column_stack([n, p, y, py, centered, product]).reshape(21, 2, 6)
    full = values.sum(axis=0)
    rows = np.concatenate([full[None], values[draws].sum(axis=1), full-values])
    size, sums = rows[:, :, :1], rows[:, :, 1:]
    require((size > 0).all(), "empty price stratum")
    mixes = dict(observed=sums.sum(axis=1)/size.sum(axis=1),
                 fixed=((sums/size)*WEIGHTS[None, :, None]).sum(axis=1))
    result = {}
    ref = m4d.sample(table, draws)
    for mix, v in mixes.items():
        mp, my, mpy, within, group_product = v.T
        total = -2*(mpy-mp*my)
        between = group_product-mp*my
        match(total, -2*(within+between))
        match(total, ref[mix][:, m4d.TERMS.index("negative_twice_covariance")])
        result[mix] = np.column_stack([total, -2*within, -2*between])
    return result, weekly


def analyze(repo=Path(".")):
    prior = {}
    for key, pin in PINS.items():
        path = repo/f"docs/research/implementations/2026-12-27-ncaabb-04-{key}.csv"
        require(sha256(path.read_bytes()).hexdigest() == pin, "M4d "+key)
        prior[key] = pd.read_csv(path, float_precision="round_trip")
    rng = np.random.default_rng(27052025)
    annual, tables = {}, []
    for year, t in prior["weekly"].groupby("season"):
        require(t.games.sum() == {2022: 2829, 2023: 2972}[year], "season coverage")
        annual[year], cells = split(t, rng.integers(21, size=(10000, 21)))
        tables.append(cells)
    weekly = pd.concat(tables, ignore_index=True)
    removed = weekly.groupby(["season", "week"], as_index=False).games.sum()
    removed.columns = ["omitted_season", "omitted_week", "games_removed"]
    require(len(removed) == 42 and removed.games_removed.gt(0).sum() == 28, "active weeks")
    effects, omissions = [], []
    for mix, a in annual[2022].items():
        b = annual[2023][mix]
        delta = np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])
        match(delta[:, 0], delta[:, 1]+delta[:, 2])
        out = removed.assign(mix=mix)
        out[TERMS] = delta[10001:]
        old = prior["omissions"].query("mix == @mix").reset_index(drop=True)
        require(out.omitted_week.equals(old.omitted_week)
                and out.omitted_season.equals(old.omitted_season), "omission keys")
        match(out.games_removed, old.games_removed)
        match(out.total, old.negative_twice_covariance)
        omissions.append(out)
        ref = prior["effects"].query("mix == @mix and term == 'negative_twice_covariance'").iloc[0]
        for j, term in enumerate(TERMS):
            row = dict(mix=mix, term=term)
            for label, vals in [("s2022", a), ("s2023", b), ("change", delta)]:
                row[label] = vals[0, j]
                row[label+"_lo"], row[label+"_hi"] = np.quantile(vals[1:10001, j], [.025, .975])
                if term == "total":
                    for key in [label, label+"_lo", label+"_hi"]:
                        match(row[key], ref[key])
            v = out[term]
            effects.append(dict(**row, positive=v.gt(0).sum(),
                                active_positive=(v.gt(0) & out.games_removed.gt(0)).sum(),
                                omit_min=v.min(), omit_max=v.max()))
    return pd.DataFrame(effects), pd.concat(omissions, ignore_index=True), weekly
