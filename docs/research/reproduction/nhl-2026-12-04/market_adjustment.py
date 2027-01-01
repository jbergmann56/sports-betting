"""Decompose historical paired Brier gaps against the normalized home moneyline."""
import csv
import sys
from math import fsum, sqrt
from pathlib import Path

from november_linkage import write_once
from window_variance import MODELS, inputs, pinned, render

PLAN = "38504242e8e8fd02ae5950221b116efcf8896fa73d070002b0147bc3e9c1ba8a"
REFERENCES = {
    "opening_brier.csv": "2fb6b348553fee8cf159ed707bd1a8bd2a424fb2a74c95aff474a6cca08cec96",
    "opening_brier_weeks.csv": "3f660afd1733d4982433ea95b83e9774ae2d47614b997d52aa6e8da4820eaecf",
}


def measure(games, model, sample, omit=""):
    if model not in MODELS[1:] or sample not in ("full", "retained"):
        raise ValueError("Unknown comparison")
    if len({g["gid"] for g in games}) != len(games):
        raise ValueError("Duplicate physical game")
    if omit and not any(g["monday"] == omit for g in games):
        raise ValueError("Unknown week")
    rows = [g for g in games if g["monday"] != omit and (sample == "full" or not g["fallback"])]
    if not rows or any(g["y"] not in (0, 1) or not all(0 < g[m] < 1 for m in (model, "Market"))
                       for g in rows):
        raise ValueError("Missing paired forecast or result")
    n = len(rows)
    squared = fsum((g[model]-g["Market"])**2 for g in rows)/n
    alignment = 2*fsum((g[model]-g["Market"])*(g["y"]-g["Market"]) for g in rows)/n
    gap = fsum((g[model]-g["y"])**2-(g["Market"]-g["y"])**2 for g in rows)/n
    assert abs(squared-alignment-gap) < 1e-12
    return dict(model=model, sample=sample, omitted_monday=omit, games=n,
                dates=len({g["day"] for g in rows}), weeks=len({g["monday"] for g in rows}),
                fallbacks=sum(g["fallback"] for g in rows), rms_adjustment=sqrt(squared),
                mean_square=squared, twice_alignment=alignment, brier_gap=gap)


def reports(root, db, downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pinned("../../decisions/2027-01-01-nhl-opening-brier.md", PLAN)
    prior = {(int(r["season_end"]), r["model"], r["sample"], r["omitted_monday"]): r
             for file, digest in REFERENCES.items()
             for r in csv.DictReader(pinned(file, digest).decode().splitlines())
             if r["sample"] in ("full", "retained")}
    assert len(prior) == 48
    main, cuts = [], []
    for year in (2024, 2025):
        games = inputs(root, db, downloads, year)
        weeks = sorted({g["monday"] for g in games})
        assert len(weeks) == 28
        for model in MODELS[1:]:
            for sample in ("full", "retained"):
                for omit in ["", *weeks]:
                    r = measure(games, model, sample, omit)
                    ref = prior.pop((year, model, sample, omit), None)
                    if ref:
                        assert all(int(ref[k]) == r[k] for k in ("games", "dates", "weeks"))
                        assert abs(float(ref["difference"])-r["brier_gap"]) < 1e-12
                    (cuts if omit else main).append(dict(season_end=year, fit_through=year-1, **r))
    assert not prior and len(main) == 8 and len(cuts) == 224
    return {"market_adjustment": render(main), "market_adjustment_weeks": render(cuts)}


if __name__ == "__main__":
    for name, body in reports(*map(Path, sys.argv[1:])).items():
        write_once(name, body)
