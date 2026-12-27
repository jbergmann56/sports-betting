"""M4c. Compare V4 Brier changes by archived rating phase after opening weeks."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_after_openers as m4b
from scripts.research.ncaabb.spread_price_mix import require, WEIGHTS
from scripts.research.ncaabb.spread_market_midpoint import match

PINS = {
    "effects": "afe9ef3683e572b8da18a332d7b2cc8d4a270963a6dd9594e8117cc4a69579a4",
    "omissions": "f99ddfcbdc3a094316925685ed097030b836e79c9307227ee433b5532ca301f8",
    "weekly": "632f27450113183289e43c884202a30eb90215bce91a85b0837b9f96616de249",
    "coverage": "09d2696208cf2a3b5ee059f682b4810e143d701789b792496f7b4f0581279899",
}
PHASES = ["prior", "current"]


def cohort(package, x):
    g = x.loc[x.week != x.groupby("season").week.transform("min")].copy()
    path = "training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv"
    cols = ["game_id", "season", "game_date", "model_week", "model_week_source",
            "model_early_season", "model_srs_snapshot_season", "model_week_rule_safe"]
    with ZipFile(package) as z:
        require(sha256(z.read(path)).hexdigest() ==
                "9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179", "master")
        d = pd.read_csv(z.open(path), usecols=cols, dtype={"game_id": str},
                        low_memory=False).set_index("game_id", verify_integrity=True).loc[g.index]
    require(len(g) == 9685 and g.index.is_unique and d.season.eq(g.season).all()
            and d.game_date.eq(g.game_date).all() and d.model_week_rule_safe.eq(True).all(),
            "master membership")
    early = d.model_early_season
    missing = d.model_week.isna()
    require(early.isin([True, False]).all() and d.model_srs_snapshot_season.eq(
        d.season-early.astype(int)).all(), "phase or snapshot")
    require((missing | d.model_week.lt(8).eq(early)).all() and missing.sum() == 3
            and missing.eq(d.model_week_source.eq("Source regime agrees; exact week code differs")).all()
            and early[missing].all(), "week code")
    src = d.model_week_source
    g["source"] = np.select([src.eq("Observed source WEEK"), missing,
                             src.str.contains("inferred", case=False, na=False)],
                            ["observed", "phase_only", "inferred"], default="unknown")
    require(not g.source.eq("unknown").any(), "unclassified week")
    return g.assign(phase=np.where(early, "prior", "current"), games=1,
                    brier=(g.v4-g.y)**2, midpoint=((g.v4+.5)/2-g.y)**2)


def weekly(g):
    grid = pd.MultiIndex.from_product([sorted(g.week.unique()), PHASES, [True, False]],
                                      names=["week", "phase", "equal"])
    return g.groupby(grid.names)[["games", "brier"]].sum().reindex(grid, fill_value=0).reset_index()


def scores(n, loss):
    # Axes are sample, phase, price. A fixed-price mean requires both prices.
    price = np.divide(loss, n, out=np.full_like(loss, np.nan, dtype=float), where=n > 0)
    size = n.sum(axis=2)
    obs = np.divide(loss.sum(axis=2), size, out=np.full_like(size, np.nan, dtype=float),
                    where=size > 0)
    return dict(observed=obs, fixed=(price*WEIGHTS).sum(axis=2))


def sample(t, draws, ref):
    require(t.phase.tolist() == ["prior", "prior", "current", "current"]*21
            and t.equal.tolist() == [True, False]*42, "grid")
    data = t[["games", "brier"]].to_numpy().reshape(21, 2, 2, 2)
    sums = data.sum(axis=0)
    rows = np.concatenate([sums[None], data[draws].sum(axis=1), sums-data])
    n, loss = rows[..., 0], rows[..., 1]
    if ref is not None:
        full = scores(n.sum(axis=1, keepdims=True), loss.sum(axis=1, keepdims=True))
        for mix, v in m4b.samples(ref, draws).items():
            match(full[mix][:, 0], v[:, 1])
    return scores(n, loss)


def analyze(package, x, repo=Path(".")):
    prior = m4b.analyze(x, repo)
    for (key, pin), frame in zip(PINS.items(), prior, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-27-ncaabb-02-{key}.csv").read_bytes()
        require(sha256(data).hexdigest() == pin and data == frame.to_csv(index=False).encode(), key)
    g = cohort(package, x)
    coverage = []
    for source, group in [("all", g), *g.groupby("source")]:
        for (year, phase), z in group.groupby(["season", "phase"]):
            coverage.append(dict(source=source, season=year, phase=phase, games=len(z),
                                 dates=z.game_date.nunique(), weeks=z.week.nunique(),
                                 first=z.game_date.min(), last=z.game_date.max(), equal=z.equal.sum(),
                                 covers=int(z.y.sum()), brier=z.brier.mean(), midpoint=z.midpoint.mean(),
                                 mean_forecast=z.v4.mean(), cover_rate=z.y.mean()))
    effects, omissions, blocks = [], [], []
    for label, pop in [("all", g), ("coded", g[g.source.ne("phase_only")])]:
        rng = np.random.default_rng(27052025)
        annual, omitted = {}, []
        for year, z in pop.groupby("season"):
            t = weekly(z)
            ref = prior[2].query("season == @year") if label == "all" else None
            annual[year] = sample(t, rng.integers(21, size=(10000, 21)), ref)
            blocks.append(t.assign(season=year, population=label))
            omitted.extend((year, wk) for wk in sorted(z.week.unique()))
        for mix, a in annual[2022].items():
            b = annual[2023][mix]
            delta = np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])
            out = pd.DataFrame(omitted, columns=["omitted_season", "omitted_week"])
            for k, term in enumerate(PHASES+["current_minus_prior"]):
                row = dict(population=label, mix=mix, term=term)
                for name, v in [("s2022", a), ("s2023", b), ("change", delta)]:
                    u = v[:, k] if k < 2 else v[:, 1]-v[:, 0]
                    bootstrap = u[1:10001]
                    row[name] = u[0]
                    row[name+"_unsupported"] = int((~np.isfinite(bootstrap)).sum())
                    row[name+"_lo"], row[name+"_hi"] = np.nanquantile(bootstrap, [.025, .975])
                deleted = u[10001:]
                out[term] = deleted
                effects.append(dict(**row, positive=(deleted > 0).sum(),
                                    supported=np.isfinite(deleted).sum(),
                                    omit_min=np.nanmin(deleted), omit_max=np.nanmax(deleted)))
            omissions.append(out.assign(population=label, mix=mix))
    return (pd.DataFrame(effects), pd.concat(omissions, ignore_index=True),
            pd.concat(blocks, ignore_index=True), pd.DataFrame(coverage))
