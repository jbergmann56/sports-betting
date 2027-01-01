"""Partition paired home moneyline Brier gaps by both historical adjustments."""
import csv
import sys
from itertools import product
from math import fsum
from pathlib import Path

from november_linkage import write_once
from window_variance import MODELS, inputs, pinned, render

PLAN = "57320c36e09550b54837d2a813e990be9d329e2036c0f752defbb06ed86a0d9c"
REFERENCES = {
    "market_adjustment.csv": "89ec026a549aac63d599b490aaf5fe92eeb43122fe6d728e88b5841c6014b05d",
    "market_adjustment_weeks.csv": "d16c57b1831a7d35cdbf336de1426c3009ce65a58d5cdd3e2925b7c9bef3ab85",
}
DIRECTIONS = ("above", "below", "equal")


def partition(games, sample, omit=""):
    if sample not in ("full", "retained") or len({g["gid"] for g in games}) != len(games):
        raise ValueError("Unknown sample or duplicate game")
    if omit and not any(g["monday"] == omit for g in games):
        raise ValueError("Unknown week")
    groups = {key: [] for key in product(DIRECTIONS, repeat=2)}
    for g in games:
        if g["monday"] == omit or (sample == "retained" and g["fallback"]):
            continue
        if g["y"] not in (0, 1) or not all(0 < g[m] < 1 for m in MODELS):
            raise ValueError("Incomplete pair")
        q = g["Market"]
        key = tuple("above" if g[m] > q else "below" if g[m] < q else "equal" for m in MODELS[1:])
        groups[key].append(g)
    total = sum(map(len, groups.values()))
    if not total:
        raise ValueError("Empty comparison")
    rows = []
    for (short, expanded), group in groups.items():
        size = len(group)
        row = dict(sample=sample, omitted_monday=omit, short_direction=short,
                   expanded_direction=expanded, games=size, total=total, dates=len({g["day"] for g in group}),
                   weeks=len({g["monday"] for g in group}), fallbacks=sum(g["fallback"] for g in group),
                   status="OBSERVED" if size else "NO_GAMES")
        for label, model in zip(("short", "expanded"), MODELS[1:], strict=True):
            gap = fsum((g[model]-g["y"])**2-(g["Market"]-g["y"])**2 for g in group)
            row[label+"_gap"] = gap/size if size else None
            row[label+"_contribution"] = gap/total if size else None
        rows.append(row)
    return rows


def reports(root, db, downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pinned("../../decisions/2027-01-01-nhl-market-adjustment.md", PLAN)
    prior = {(int(r["season_end"]), r["model"], r["sample"], r["omitted_monday"]): r
             for file, digest in REFERENCES.items()
             for r in csv.DictReader(pinned(file, digest).decode().splitlines())}
    assert len(prior) == 232
    summary, cuts = [], []
    for year in (2024, 2025):
        games = inputs(root, db, downloads, year)
        weeks = sorted({g["monday"] for g in games})
        assert len(weeks) == 28
        for sample in ("full", "retained"):
            for omit in ["", *weeks]:
                rows = partition(games, sample, omit)
                for label, model in zip(("short", "expanded"), MODELS[1:], strict=True):
                    ref = prior.pop((year, model, sample, omit))
                    assert all(sum(x[k] for x in rows) == int(ref[k]) for k in ("games", "fallbacks"))
                    gap = fsum(x[label+"_contribution"] for x in rows if x["games"])
                    assert abs(gap-float(ref["brier_gap"])) < 1e-12
                (cuts if omit else summary).extend(dict(season_end=year, fit_through=year-1, **r) for r in rows)
    assert not prior and len(summary) == 36 and len(cuts) == 1008
    return {"joint_direction": render(summary), "joint_direction_weeks": render(cuts)}


if __name__ == "__main__":
    for name, body in reports(*map(Path, sys.argv[1:])).items():
        write_once(name, body)
