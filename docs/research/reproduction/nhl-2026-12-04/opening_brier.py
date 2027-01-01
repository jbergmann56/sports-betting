"""Paired per-game home ML Brier differences, preserving historical source groups."""
import csv
import sys
from math import fsum
from pathlib import Path

from november_linkage import write_once
from window_variance import MODELS, inputs, pinned, render

PLAN = "e67b4dba7ca44107a128913a45ec7e752d29228fc9cc26f67a0349e59569a8e2"
SOURCES = "bc5cdf2235ebf5456d3426b6b0142d3e5de572cd44e508a8e4386b235329f581"
TOTALS = "a0e20ed8c5604469de7bb0a59d3cce9d64d19a978597cadee61da175eff8c42c"


def compare(games, model, omit=""):
    if model not in MODELS[1:] or len({g["gid"] for g in games}) != len(games):
        raise ValueError("Invalid model or duplicate game")
    if omit and not any(g["fallback"] and g["monday"] == omit for g in games):
        raise ValueError("Week has no opening price")
    kept = [g for g in games if g["monday"] != omit]
    dates = {g["day"] for g in kept if g["fallback"]}
    groups = dict(full=kept, retained=[], opening=[], same_date=[], unaffected=[])
    for g in kept:
        if g["y"] not in (0, 1) or not all(0 < g[m] < 1 for m in ("Market", model)):
            raise ValueError("Incomplete pair")
        if g["fallback"]:
            groups["opening"].append(g)
        else:
            groups["retained"].append(g)
            groups["same_date" if g["day"] in dates else "unaffected"].append(g)
    if not groups["retained"]:
        raise ValueError("No paired comparison")
    rows = []
    for name, group in groups.items():
        n = len(group)
        def error(m):
            return fsum((g[m]-g["y"])**2 for g in group)/n if n else None
        a, b = error(model), error("Market")
        gap = a-b if n else None
        rows.append(dict(model=model, omitted_monday=omit, sample=name, games=n,
                         dates=len({g["day"] for g in group}), weeks=len({g["monday"] for g in group}),
                         status="OBSERVED" if n else "NO_GAMES", brier=a, market=b, difference=gap,
                         change_from_full=gap-rows[0]["difference"] if n and name == "retained" else None))
    for target, pieces in ((rows[0], rows[2:]), (rows[1], rows[3:])):
        assert sum(r["games"] for r in pieces) == target["games"]
        for key in ("brier", "market", "difference"):
            mean = fsum(r[key]*r["games"] for r in pieces if r["games"])/target["games"]
            assert abs(mean-target[key]) < 1e-12
    return rows


def reports(root, db, downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pinned("../../decisions/2027-01-01-nhl-opening-effect.md", PLAN)
    sources = list(csv.DictReader(pinned("opening_effect_sources.csv", SOURCES).decode().splitlines()))
    ref = {(int(r["season_end"]), r["model"]): float(r["brier"])
           for r in csv.DictReader(pinned("window_variance.csv", TOTALS).decode().splitlines())}
    summary, cuts = [], []
    for year in (2024, 2025):
        games = inputs(root, db, downloads, year)
        archive = [(r["game_id"], r["date"], r["ml_direct_selected_book"])
                   for r in sources if int(r["season_end"]) == year]
        actual = [(g["gid"], str(g["day"]), g["book"]) for g in games if g["fallback"]]
        assert sorted(actual) == sorted(archive)
        weeks = sorted({g["monday"] for g in games if g["fallback"]})
        for model in MODELS[1:]:
            for omit in ["", *weeks]:
                result = compare(games, model, omit)
                if not omit:
                    assert abs(result[0]["brier"]-ref[year, model]) < 1e-12
                    assert abs(result[0]["market"]-ref[year, "Market"]) < 1e-12
                (cuts if omit else summary).extend(dict(season_end=year, fit_through=year-1, **r)
                                                    for r in result)
    return {"opening_brier": render(summary), "opening_brier_weeks": render(cuts)}


if __name__ == "__main__":
    for name, body in reports(*map(Path, sys.argv[1:])).items():
        write_once(name, body)
