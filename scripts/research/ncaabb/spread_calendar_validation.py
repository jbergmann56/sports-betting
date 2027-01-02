"""M5a–c. Historical spread diagnostics without requiring two-sided prices."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_current_correlation as m4f
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import require
from scripts.research.ncaabb.spread_probability import forecasts

PINS = {
    "effects": "bb71e23609a67f4f9f3f108ce89e3063b8391270e805cf2cc75aa777d73a859e",
    "omissions": "36818930ef834f7d828ba24c1cc196be1006ec4898abfc797dd60056787505a6",
    "weekly": "3effdd70ad51f39c5fabfb765a75be249b5cfac13565d3493335874d28920b58",
}
TERMS = ["r", "forecast_sd", "outcome_sd", "covariance", "brier", "excess"]
SUMS = ["games", "cross", "pp", "yy", "loss"]


def audit(package, reference):
    u, _, d = forecasts(package)
    require(len(d) == 24714 and len(u) == 21197 and u.index.is_unique, "population")
    cols = ("game_id season game_date model_week model_week_source model_early_season "
            "model_srs_snapshot_season spread_bookmaker spread_source away_score home_score "
            "home_spread away_spread_result home_spread_result").split()
    with ZipFile(package) as archive:
        raw = pd.read_csv(archive.open("training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv"),
                          usecols=cols, dtype={"game_id": str}, low_memory=False)
    master = raw.set_index("game_id", verify_integrity=True).loc[u.index]
    require(master[["season", "game_date"]].equals(u[["season", "game_date"]]), "key mismatch")
    t = u.join(master.drop(columns=["season", "game_date"])).join(d[["away_spread", "actual_away_margin"]])
    margin = t.away_score-t.home_score
    result = margin+t.away_spread
    require(t.v4.between(0, 1).all() and np.isfinite(result).all() and result.ne(0).all()
            and t.home_spread.eq(-t.away_spread).all() and margin.eq(t.actual_away_margin).all()
            and result.gt(0).eq(t.y).all() and t.away_spread_result.eq(np.where(t.y, "Win", "Loss")).all()
            and t.home_spread_result.eq(np.where(t.y, "Loss", "Win")).all(), "line or result")
    require(t.spread_source.eq("Historical odds archive").all() and t.spread_bookmaker.notna().all()
            and t.lead.gt(0).all() and t.model_early_season.isin([True, False]).all(), "source")
    dates = pd.to_datetime(t.game_date)
    t["week"] = dates-pd.to_timedelta(dates.dt.weekday, unit="D")
    t["opening"] = t.week.eq(t.groupby("season").week.transform("min"))
    t["eligible"] = ~t.opening & ~t.model_early_season
    unknown = t[t.model_week.isna()]
    require(len(unknown) == 4 and unknown.model_early_season.all()
            and unknown.model_srs_snapshot_season.eq(unknown.season-1).all()
            and unknown.model_week_source.eq("Source regime agrees; exact week code differs").all(),
            "unresolved week outside prior phase")
    known = t[t.model_week.notna()]
    require(known.model_week.lt(8).eq(known.model_early_season).all(), "week boundary")
    h = t[t.eligible].copy()
    require(h.model_week.ge(8).all() and h.model_srs_snapshot_season.eq(h.season).all()
            and not h.missing_max.any() and t[t.opening].model_early_season.all(), "phase or date")
    src = h.model_week_source
    require((src.eq("Observed source WEEK") | src.str.contains("inferred", case=False, na=False)).all(),
            "unknown week provenance")
    require(h[h.season.le(2023)].index.sort_values().equals(reference.index.sort_values()), "M4f IDs")
    match(h.loc[reference.index, ["v4", "y"]].to_numpy(), reference[["v4", "y"]].to_numpy())
    rows = []
    for year, v in t.groupby("season"):
        z = h[h.season == year]
        screen = d[d.season == year]
        require(len(screen) == len(v)+screen.pushed.sum() and len(z) > 0, "accounting")
        rows.append(dict(season=year, screened=len(screen), pushes=int(screen.pushed.sum()),
                         candidates=len(v), opening=v.opening.sum(),
                         prior_after_open=(~v.opening & v.model_early_season).sum(),
                         games=len(z), covers=int(z.y.sum()), first=z.game_date.min(), last=z.game_date.max(),
                         dates=z.game_date.nunique(), active=z.week.nunique(), grid=v.week.nunique()-1,
                         inferred=z.model_week_source.str.contains("inferred", case=False).sum(),
                         full_prices=z.complete_price.eq(True).sum(), books=z.spread_bookmaker.nunique(),
                         min_lead=z.lead.min(), median_lead=z.lead.median(), max_lead=z.lead.max(),
                         mean_forecast=z.v4.mean(), cover_rate=z.y.mean(),
                         id_sha256=sha256("\n".join(sorted(z.index)).encode()).hexdigest()))
    books = h.groupby(["season", "spread_bookmaker"]).size().reset_index(name="games")
    return t, pd.DataFrame(rows), books


def weekly(g):
    weeks = sorted(g.loc[~g.opening, "week"].unique())
    u = g[g.eligible]
    means = u.groupby("week")[["v4", "y"]].transform("mean")
    p, y = u.v4-means.v4, u.y-means.y
    cells = pd.DataFrame(dict(week=u.week, games=1, cross=p*y, pp=p*p, yy=y*y, loss=(u.v4-u.y)**2))
    return cells.groupby("week").sum().reindex(weeks, fill_value=0).reset_index()


def samples(t, draws):
    data = t[SUMS].to_numpy()
    full = data.sum(axis=0)
    totals = np.concatenate([full[None], data[draws].sum(axis=1), full-data])
    require((totals[:, 0] > 0).all(), "empty sample")
    moments = totals[:, 1:]/totals[:, :1]
    return np.column_stack([m4f.standardize(moments[:, :3]), moments[:, 3], moments[:, 3]-.25])


def analyze(package, reference, repo=Path(".")):
    root = repo/"docs/research/implementations"
    for (name, pin), frame in zip(PINS.items(), m4f.analyze(repo), strict=True):
        data = (root/f"2026-12-27-ncaabb-06-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == pin and frame.to_csv(index=False).encode() == data, name)
    old = pd.read_csv(root/"2026-12-27-ncaabb-04-weekly.csv", parse_dates=["week"],
                      float_precision="round_trip")
    t, coverage, books = audit(package, reference)
    rng = np.random.default_rng(27052025)
    annual, grids, bridge = {}, {}, {}
    for year, g in t.groupby("season"):
        table = weekly(g)
        require(len(table) == 21 and table.week.diff().dropna().eq(pd.Timedelta(days=7)).all(),
                "post-opening calendar grid")
        grids[year] = table.assign(season=year)
        draws = rng.integers(len(table), size=(10000, len(table)))
        vals = annual[year] = samples(table, draws)
        if year <= 2023:
            ref = old[old.season == year]
            pooled = ref.groupby("week").sum(numeric_only=True).reset_index()
            require(table.week.equals(pooled.week), "calendar")
            match(table.games, pooled.games)
            match(vals[:, 4], m4f.m4e.m4d.sample(ref, draws)["observed"][:, 0])
            original = m4f.sample(ref, draws)[0]["observed"][:, 0]
            bridge[year] = vals[:, 0]-original
    require(list(annual) == [2022, 2023, 2024, 2025], "season coverage")
    effects, omissions = [], []
    for year in (2023, 2024, 2025):
        a, b = annual[2022], annual[year]
        terms = TERMS.copy()
        if year == 2023:
            a, b = np.column_stack([a, bridge[2022]]), np.column_stack([b, bridge[2023]])
            terms.append("paired_r_shift")
        diff = np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])
        out = pd.concat([grids[2022], grids[year]], ignore_index=True)[["season", "week", "games"]]
        out[terms] = diff[10001:]
        out["year_excess"] = np.r_[np.repeat(b[0, 5], len(grids[2022])), b[10001:, 5]]
        omissions.append(out.assign(comparison=year))
        for k, term in enumerate(terms):
            row = dict(year=year, term=term)
            for name, values in [("baseline", a), ("later", b), ("change", diff)]:
                row[name] = values[0, k]
                row[name+"_lo"], row[name+"_hi"] = np.quantile(values[1:10001, k], [.025, .975])
            v = out[term]
            active = out.games.gt(0)
            effects.append(dict(**row, deletions=len(v), active=active.sum(), negative=v.lt(0).sum(),
                                positive=v.gt(0).sum(), active_negative=v[active].lt(0).sum(),
                                active_positive=v[active].gt(0).sum(), omit_min=v.min(), omit_max=v.max()))
    return (pd.DataFrame(effects), pd.concat(omissions, ignore_index=True),
            pd.concat(grids.values(), ignore_index=True), coverage, books)
