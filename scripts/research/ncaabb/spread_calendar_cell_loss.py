"""M8c. Paired changes in proper scores under sample restriction and cell weights."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_cells as cells
from scripts.research.ncaabb import spread_calendar_fixed_effects as fixed
from scripts.research.ncaabb.spread_week_blocks import require

KEYS = ("effects", "omissions", "weeks")
PIN = "72cd35ceb1a385f17fdecd6331929e953d33be702c4c8e1a618cd024736d3974"


def cohort(package, repo=Path(".")):
    root = repo/"docs/research/implementations"

    def pinned(name, digest, **kwargs):
        path = root/("2026-12-30-ncaabb-"+name+".csv")
        require(sha256(path.read_bytes()).hexdigest() == digest, name)
        return pd.read_csv(path, **kwargs)

    weekly = pinned("02-weekly", fixed.f.PIN, parse_dates=["week"])
    old = pinned("04-effects", cells.a.PIN).query("term == 'fixed'").set_index(["year", "score"])
    previous = pinned("23-cells", PIN, parse_dates=["week"])
    games, grids, _ = fixed.a.cohort(package, repo)
    rng = np.random.default_rng(27052025)
    for year in range(2022, 2026):
        draws = rng.integers(21, size=(10000, 21))
        if year == 2022:
            continue
        grid = grids[year]
        w = weekly[weekly.year == year].reset_index(drop=True)
        require(len(grid) == 21 and pd.DatetimeIndex(w.week).equals(grid), "calendar")
        h = fixed.a.k.m.checked(games[games.season == year])
        x = cells.a.features(h[["week", "v4", "broader"]])
        x = x[x.week.isin(w.week[fixed.weights(w)[0]])]
        z = cells.assign(x)
        pd.testing.assert_frame_equal(cells.tabulate(z), previous[previous.year == year].drop(
            columns="year").reset_index(drop=True), rtol=0, atol=1e-12)
        z = z.join(h[["v4", "broader", "y", "game_date"]], validate="one_to_one")
        freq = np.vstack([np.ones(21), [np.bincount(d, minlength=21) for d in draws],
                          1-np.eye(21)])
        baseline = {}
        for score in ("brier", "log"):
            ref = fixed.regression(h, grid, freq, score, w)
            for k, val in fixed.f.stats(ref).items():
                np.testing.assert_allclose(val, old.loc[(year, score), k], rtol=0, atol=1e-12)
            baseline[score] = ref
        yield year, z, grid, freq, baseline


def blocks(z, grid, score, by_cell):
    """Loss numerators per group with common denominator. No mass in one-sided weeks."""
    require(score in ("brier", "log") and z.y.isin([0, 1]).all() and
            z.week.isin(grid).all() and z.index.is_unique, "invalid games")
    if by_cell:
        weight = z.weight
    else:
        group = z.groupby("week").reduced
        n, t = group.transform("size"), group.transform("sum")
        weight = np.where(z.reduced, n-t, t)/n
    work = pd.DataFrame(index=z.index)
    for label, mask in [("t", z.reduced), ("a", ~z.reduced)]:
        mass = weight*mask
        work["mass_"+label] = mass
        work["n_"+label] = mask.astype(int)
        for model in ("v4", "broader"):
            p = z[model]
            require(((p > 0) & (p < 1)).all(), "invalid probability")
            loss = (p-z.y)**2 if score == "brier" else -np.log(p.where(z.y == 1, 1-p))
            work[model+"_"+label] = mass*loss
    out = work.groupby(z.week).sum().reindex(grid, fill_value=0)
    np.testing.assert_allclose(out.mass_t, out.mass_a, rtol=0, atol=1e-12)
    return out


def estimates(w, freq):
    denom = freq@w.mass_t.to_numpy()
    means = {}
    for label in ("t", "a"):
        for model in ("v4", "broader"):
            key = model+"_"+label
            means[key] = np.divide(freq@w[key].to_numpy(), denom,
                                   out=np.full(len(freq), np.nan), where=denom > 0)
        means["delta_"+label] = means["broader_"+label]-means["v4_"+label]
    means["contrast"] = means["delta_t"]-means["delta_a"]
    return means


def compare(z, grid, score, freq):
    kept = z[z.weight > 0]
    series, weekly = {}, []
    for name, group, by_cell in (("full", z, False), ("restricted", kept, False),
                                 ("cells", kept, True)):
        w = blocks(group, grid, score, by_cell)
        weekly.append(w.assign(sample=name).rename_axis("week").reset_index())
        for k, values in estimates(w, freq).items():
            series[name+"_"+k] = values
    for k in ("delta_t", "delta_a", "contrast"):
        series["restriction_"+k] = series["restricted_"+k]-series["full_"+k]
        series["weighting_"+k] = series["cells_"+k]-series["restricted_"+k]
    return series, pd.concat(weekly, ignore_index=True)


def analyze(package, repo=Path(".")):
    rows, omissions, weeks = [], [], []
    for year, z, grid, freq, ref in cohort(package, repo):
        kept = z[z.weight > 0]
        shared = kept[cells.BY].drop_duplicates()
        require(shared.week.is_unique and len(shared) == (10 if year == 2025 else 0), "M8b cells")
        for score in ref:
            values, w = compare(z, grid, score, freq)
            np.testing.assert_allclose(values["full_contrast"], ref[score], atol=1e-12, rtol=0)
            weeks.append(w.assign(year=year, score=score))
            for term, v in values.items():
                if term.startswith("weighting_") and len(kept):
                    np.testing.assert_allclose(v, 0., rtol=0, atol=1e-12)
                if not np.isfinite(v[0]):
                    require(not len(kept) and np.isnan(v).all(), "missing estimate")
                    stats = dict(undefined_draws=10000, undefined_omissions=21, supported=False)
                else:
                    stats = fixed.f.stats(v)
                sample = z if term.startswith("full_") else kept
                rows.append(dict(year=year, score=score, term=term, games=len(sample),
                                 first=sample.game_date.min(), last=sample.game_date.max(), **stats))
            omissions.append(pd.DataFrame({k: v[-21:] for k, v in values.items()
                                           if "contrast" in k or "delta" in k}).assign(
                                               year=year, score=score, week=grid))
    return pd.DataFrame(rows), pd.concat(omissions, ignore_index=True), pd.concat(weeks, ignore_index=True)
