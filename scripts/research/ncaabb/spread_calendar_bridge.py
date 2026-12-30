"""M7c. Paired 2023 transition from M6k to M7a, including order sensitivity."""
from hashlib import sha256
from itertools import permutations
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_confidence as a
from scripts.research.ncaabb import spread_equal_book_sensitivity as book
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "omissions", "coverage", "orders")
STEPS = {1: "weights", 2: "prices", 4: "calendar"}
PINS = {
    "06-effects": "24c3842a30a57a3ea9f3d732b4ed8d312716b8672a48005415671c1d94399b5d",
    "06-omissions": "bbedaaf11024a7f58c0cb09c1e324d608ede74257ee914315e1e5e923b75496c",
    "22-effects": "40828618dc792955ed8bc228288501371c60fb018f008aa5407faefbe83ab489",
    "22-omissions": "8ced8f11dce9607bb3d28e3017e7ccaf0f1c8f82539d3a3d2a399be9eaef7974",
}
match = book.ws.match


def cohort(package):
    x, _ = book.dm.verified(package)
    phase = a.phase.cohort(package, x)
    current = phase[phase.phase == "current"]
    data, coverage, _ = a.cv.audit(package, current)
    year = data.season.eq(2023)
    grid = pd.DatetimeIndex(sorted(data.loc[year & ~data.opening, "week"].unique()))
    require(grid.equals(pd.date_range(grid.min(), periods=21, freq="W-MON")), "calendar")
    h = data[year & data.eligible]
    g = a.k.m.checked(current.loc[h.index])
    book.dm.losses(g)
    require(g.book.equals(h.spread_bookmaker) and g.week.equals(h.week)
            and g.y.equals(h.y) and len(g) == 2972, "calendar keys")
    require(coverage.set_index("season").loc[2023, "id_sha256"] ==
            "8c176ba75abff79b3003d61fe6c546cf19b99409c6515c29a6dac27a57895524", "IDs")
    common = book.dm.cw.common_mask(data).loc[h.index]
    return g.assign(common=common, week8=h.model_week.eq(8), base=common & h.model_week.gt(8)), grid


def cells(g, grid, draws):
    """Bit 1 gives equal game weights, 2 all prices, 4 the full calendar."""
    require(g.index.is_unique and g.week.isin(grid).all() and g.book.notna().all()
            and g[["base", "equal"]].isin([True, False]).all().all(), "membership")
    result = {}
    for mask in (0, 2, 4, 6):
        h = g[(g.equal | bool(mask & 2)) & (g.base | bool(mask & 4))]
        dk = h.book.eq("draftkings")
        require(dk.any() and (~dk).any(), "empty fixed stratum")
        def score(z):
            tab, _ = a.values(z, grid, draws)
            return tab[["brier_contrast", "log_contrast"]].to_numpy()
        result[mask] = sum(w*score(z) for w, z in zip(book.ws.WEIGHTS, (h[dk], h[~dk]), strict=True))
        result[mask+1] = score(h)
    return result


def paths(scores):
    delta = scores[7]-scores[0]
    estimates = {f"cell_{i}": scores[i] for i in range(8)}
    estimates["net"] = delta
    rows, changes = [], {name: [] for name in STEPS.values()}
    for order in permutations(STEPS):
        mask = 0
        for bit in order:
            step = STEPS[bit]
            diff = scores[mask+bit]-scores[mask]
            changes[step].append(diff)
            rows.append(dict(order="-".join(STEPS[b] for b in order), step=step,
                             start=mask, end=mask+bit, brier=diff[0, 0], log=diff[0, 1]))
            mask += bit
        match(sum(c[-1] for c in changes.values()), delta)
    for name, change in changes.items():
        estimates["step_"+name] = change[0]
        estimates["average_"+name] = np.mean(change, axis=0)
    match(sum(estimates["average_"+n] for n in changes), delta)
    return estimates, pd.DataFrame(rows)


def check(scores, grid, repo):
    refs = {}
    for key, pin in PINS.items():
        f = repo/f"docs/research/implementations/2026-12-29-ncaabb-{key}.csv"
        require(sha256(f.read_bytes()).hexdigest() == pin, "reference changed")
        refs[key] = pd.read_csv(f)
    for slot, mask in (("06", 0), ("22", 7)):
        condition = "method == 'fixed' and category == 'toward_minus_away'" if mask == 0 else "year == 2023"
        eff = refs[slot+"-effects"].query(condition).set_index("term")
        omit = refs[slot+"-omissions"].query(condition)
        require(pd.DatetimeIndex(omit.week).equals(grid), "paired calendar")
        for i, metric in enumerate(("brier", "log")):
            term = metric+("_full" if mask == 0 else "_contrast")
            keys = ["estimate", "lo", "hi"] if mask == 0 else ["estimate", "low", "high"]
            v = scores[mask][:, i]
            match([v[0], *np.quantile(v[1:10001], [.025, .975])], eff.loc[term, keys].to_numpy(float))
            match(v[-21:], omit[term])


def analyze(package, repo=Path(".")):
    g, grid = cohort(package)
    rng = np.random.default_rng(27052025)
    rng.integers(21, size=(10000, 21))
    draws = rng.integers(21, size=(10000, 21))
    scores = cells(g, grid, draws)
    check(scores, grid, repo)
    estimates, orders = paths(scores)
    extra = grid.get_indexer(g.loc[~g.base, "week"].unique())
    no_extra = ~np.isin(draws, extra).any(axis=1)
    match(estimates["step_calendar"][1:10001][no_extra], 0.)
    groups = a.groups(g)
    support = []
    for label, h in (("base_equal", g[g.base & g.equal]), ("base_unequal", g[g.base & ~g.equal]),
                     ("expanded_equal", g[~g.base & g.equal]), ("expanded_unequal", g[~g.base & ~g.equal])):
        support.append(dict(group=label, games=len(h), dk=h.book.eq("draftkings").sum(),
                            first=h.game_date.min(), last=h.game_date.max(), active=h.week.nunique(),
                            week8=h.week8.sum(), outside_common=(~h.common).sum(), covers=h.y.sum(),
                            min_lead=h.lead.min(), max_lead=h.lead.max(),
                            **{k: int(groups.loc[h.index].eq(k).sum()) for k in a.GROUPS}))
    match([support[0]["games"], support[1]["games"], len(g)], [2465, 162, 2972])
    rows, leaves = [], []
    for name, values in estimates.items():
        for metric, v in zip(("brier", "log"), values.T, strict=True):
            lo, hi = np.percentile(v[1:10001], [2.5, 97.5])
            leave = v[-21:]
            neg, pos = int((leave < 0).sum()), int((leave > 0).sum())
            rows.append(dict(name=name, metric=metric, estimate=v[0], lo=lo, hi=hi,
                             draws_without_extra=int(no_extra.sum()),
                             negative=neg, positive=pos, omit_min=leave.min(), omit_max=leave.max(),
                             supported=(hi < 0 and neg == 21) or (lo > 0 and pos == 21)))
        leaves.append(pd.DataFrame(dict(name=name, week=grid, brier=values[-21:, 0], log=values[-21:, 1])))
    return pd.DataFrame(rows), pd.concat(leaves, ignore_index=True), pd.DataFrame(support), orders
