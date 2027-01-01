"""Squared daily home-win rate error by eligible slate size and price edition."""
import csv
from collections import defaultdict
from itertools import combinations
from math import fsum

from window_variance import MODELS, inputs, pinned, render

PLAN = "ab1290d3f6c042129b2c1fc62d270debf6cc8fe10934f360bc7d143c54696e03"
DAILY = "06f7b8dace5cac51506f62799e566eaa600404cad5366bb513eba589475edc3d"
TOTAL = "a0e20ed8c5604469de7bb0a59d3cce9d64d19a978597cadee61da175eff8c42c"
TERMS = ("individual", "cross_game", "daily_squared")


def parts(errors):
    n = len(errors)
    if not n:
        raise ValueError("Missing slate")
    individual = fsum(x*x for x in errors)/n**2
    cross = 2*fsum(a*b for a, b in combinations(errors, 2))/n**2
    daily = (fsum(errors)/n)**2
    assert abs(daily-individual-cross) < 1e-12
    return dict(individual=individual, cross_game=cross, daily_squared=daily)


def by_day(games, year, sample):
    if sample not in ("all", "no_opening") or len({g["gid"] for g in games}) != len(games):
        raise ValueError("Unknown sample or duplicate game")
    groups = defaultdict(list)
    for g in games:
        if sample == "all" or not g["fallback"]:
            groups[g["day"]].append(g)
    out = []
    for day, group in sorted(groups.items()):
        monday, = {g["monday"] for g in group}
        for m in MODELS:
            out.append(dict(season_end=year, sample=sample, day=day, monday=monday,
                            games=len(group), fallbacks=sum(g["fallback"] for g in group),
                            model=m, **parts([g[m]-g["y"] for g in group])))
    return out


def aggregate(rows, scope, weight, omitted=""):
    if weight not in ("date", "game") or (omitted and not any(r["monday"] == omitted for r in rows)):
        raise ValueError("Unknown weighting or week")
    year, = {r["season_end"] for r in rows}
    sample, = {r["sample"] for r in rows}
    kept = [r for r in rows if r["monday"] != omitted and (
        scope == "all" or (scope == "multiple" and r["games"] > 1) or r["games"] == scope)]
    if not kept:
        raise ValueError("Empty subset")
    out = []
    for model in MODELS:
        days = [r for r in kept if r["model"] == model]
        identities = [(d["day"], d["games"]) for d in days]
        if model == "Market":
            reference = identities
        if identities != reference or not days:
            raise ValueError("Unmatched daily coverage")
        w = [1 if weight == "date" else d["games"] for d in days]
        row = dict(season_end=year, sample=sample, scope=scope, weight=weight, omitted=omitted,
                   model=model, dates=len(days), games=sum(d["games"] for d in days),
                   fallbacks=sum(d["fallbacks"] for d in days))
        for k in TERMS:
            row[k] = fsum(i*d[k] for i, d in zip(w, days))/sum(w)
            row[k+"_vs_market"] = row[k]-out[0][k] if out else 0.
        assert abs(row["individual_vs_market"]+row["cross_game_vs_market"]-row["daily_squared_vs_market"]) < 1e-12
        out.append(row)
    return out


def reports(root, db, downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pinned("../../decisions/2027-01-01-nhl-window-variance.md", PLAN)
    refs = {(r["day"], r["model"]): r for r in csv.DictReader(
        pinned("window_variance_days.csv", DAILY).decode().splitlines())}
    totals = {(int(r["season_end"]), r["model"]): r for r in csv.DictReader(
        pinned("window_variance.csv", TOTAL).decode().splitlines())}
    full, sizes, cuts, daily = [], [], [], []
    for year in (2024, 2025):
        games = inputs(root, db, downloads, year)
        for sample in ("all", "no_opening"):
            rows = by_day(games, year, sample)
            daily.extend(rows)
            if sample == "all":
                for r in rows:
                    prev = refs.pop((str(r["day"]), r["model"]))
                    assert int(prev["games"]) == r["games"]
                    assert abs(float(prev["daily_mean_squared"])-r["daily_squared"]) < 1e-12
            weeks = sorted({r["monday"] for r in rows})
            assert len(weeks) == 28
            for n in sorted({r["games"] for r in rows}):
                # Within one exact size, game and date weighting coincide.
                sizes.extend(aggregate(rows, n, "date"))
            for scope in ("all", "multiple"):
                for weight in ("game", "date"):
                    result = aggregate(rows, scope, weight)
                    if (sample, scope, weight) == ("all", "all", "game"):
                        for r in result:
                            ref = totals.pop((year, r["model"]))
                            assert abs(float(ref["daily_mean_squared"])-r["daily_squared"]) < 1e-12
                    full.extend(result)
                    for week in weeks:
                        cuts.extend(aggregate(rows, scope, weight, week))
    assert not refs and not totals
    return {"slate_error": render(full), "slate_error_sizes": render(sizes),
            "slate_error_days": render(daily), "slate_error_cuts": render(cuts)}
