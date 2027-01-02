"""Archived Day-0 home moneylines vs normalized prices. No refits."""
from collections import defaultdict
from math import fsum
from statistics import mean

import common_ml
import ml_replication
from historical_covariance import components
from momentum_editions import render
from publisher_ranks import pinned

PLAN = "4d8ec718505e894cc514e08b3199b8f48e66c6ce7beab35d01affd3a5992c367"
PINS = {
    2024: ("common_ml_metrics.csv", "b0f5fee14866eb9934a654d4665becb27c2fb00f2164ae22bf5943d29eb202da"),
    2025: ("ml_replication_metrics.csv", "cb840554eabcadc17fa303d63261a4c5c5126d7f043b5e82434867f075d35b27"),
}
MODELS = ("Market", "Day0_short", "Day0_expanded")
TERMS = ("daily_mean_squared", "forecast_var", "outcome_var", "minus_twice_cov", "brier")


def inputs(root, db, downloads, year):
    folder = root/"NHL_RESEARCH_20261204/NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE/nested_NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3"
    module = {2024: common_ml, 2025: ml_replication}[year]
    games = module.cohort(db, downloads, root/"NHL_RESEARCH_20261205_RECOVERED", folder)
    name, digest = PINS[year]
    assert module.render(games)[name].encode() == pinned(name, digest)
    walk = module.regular(folder/common_ml.WALK)
    for g in games:
        r = walk[g["gid"]]
        assert int(r["prediction_fit_through_season"]) == year-1
        assert r["feature_cutoff_exclusive"] == r["date"]
        g["analysis_week"] = int(r["analysis_week"])
        g["monday"] = g["week"].isoformat()
    assert len({g["gid"] for g in games}) == len(games) == (1310 if year == 2024 else 1312)
    return games


def daily(games, year):
    days = defaultdict(list)
    seen = set()
    for g in games:
        if g["gid"] in seen:
            raise ValueError("Duplicate game")
        seen.add(g["gid"])
        days[g["day"]].append(g)
    rows = []
    for day, group in sorted(days.items()):
        weeks = sorted({g["analysis_week"] for g in group})
        week = weeks[0] if len(weeks) == 1 else "|".join(map(str, weeks))
        monday, = {g["monday"] for g in group}
        for model in MODELS:
            pairs = [(g[model], g["y"]) for g in group]
            error = [p-y for p, y in pairs]
            row = dict(season_end=year, fit_through=year-1, day=day, analysis_week=week,
                       monday=monday, games=len(group), opening_fallbacks=sum(g["fallback"] for g in group),
                       model=model, daily_mean_squared=mean(error)**2, brier=mean(e*e for e in error),
                       **components(pairs))
            assert abs(row["brier"]-row["daily_mean_squared"]-row["within"]) < 1e-12
            rows.append(row)
    return rows


def aggregate(days):
    rows = []
    for m in MODELS:
        kept = [r for r in days if r["model"] == m]
        if not kept:
            raise ValueError("Empty sample")
        year, = {r["season_end"] for r in kept}
        n = sum(r["games"] for r in kept)
        row = dict(season_end=year, fit_through=year-1, scheme="", omitted="",
                   model=m, games=n, dates=len(kept), opening_fallbacks=sum(r["opening_fallbacks"] for r in kept))
        for k in TERMS:
            row[k] = fsum(r[k]*r["games"] for r in kept)/n
        rows.append(row)
    for r in rows:
        for k in TERMS:
            r[k+"_vs_market"] = r[k]-rows[0][k]
        assert r["outcome_var_vs_market"] == 0
        assert abs(fsum(r[k+"_vs_market"] for k in TERMS[:-1])-r["brier_vs_market"]) < 1e-12
    return rows


def omit_week(games, days, year, scheme, key):
    # Removing one archive week may leave only part of a calendar date.
    touched = {g["day"] for g in games if g[scheme] == key}
    if not touched:
        raise ValueError("Unknown week")
    keep = [r for r in days if r["day"] not in touched]
    partial = [g for g in games if g["day"] in touched and g[scheme] != key]
    result = aggregate(keep+daily(partial, year))
    for row in result:
        row.update(scheme=scheme, omitted=key)
    return result


def reports(root, db, downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pinned("../../decisions/2027-01-01-nhl-historical-covariance.md", PLAN)
    total, dates, cuts = [], [], []
    for year in PINS:
        games = inputs(root, db, downloads, year)
        days = daily(games, year)
        rows = aggregate(days)
        for r in rows:
            target = mean((g[r["model"]]-g["y"])**2 for g in games)
            assert abs(r["brier"]-target) < 1e-12
        total.extend(rows)
        dates.extend(days)
        for scheme in ("analysis_week", "monday"):
            for key in sorted({g[scheme] for g in games}):
                cuts.extend(omit_week(games, days, year, scheme, key))
    assert (len(total), len(dates), len(cuts)) == (6, 1080, 333)
    return {"window_variance": render(total), "window_variance_days": render(dates),
            "window_variance_cuts": render(cuts)}
