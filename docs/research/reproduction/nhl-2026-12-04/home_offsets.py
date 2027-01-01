"""Check the four frozen home ML offsets against subsequent market residuals."""
import csv
from math import fsum
from pathlib import Path
import sys

from day0_forward import key
from day0_training_window import original
from november_linkage import write_once
from window_variance import inputs, pinned, render

PLAN = "4b2918534eca41701f744c90255d9cfaa0284cf31ead2c27cae2b3fbb865b23c"
FITS = "7036a3d467c6d375edb026ee664f8b12de58832db121d4ecb4313bc242b7ae55"
PREVIOUS = {
    "joint_direction.csv": "5d746e76b8b0d80ca65489ea0f3fde88e6d9c890fd82a4d9f9a24437e1366add",
    "joint_direction_weeks.csv": "0632efe5e8d9b4d36148b32e29e4599741d9b4dd0008acecff9a26d2902e3503",
}
GROUPS = ("dog_large", "dog_moderate", "fav_moderate", "fav_heavy")
MODELS = ("short", "expanded")


def measure(rows, fit, total):
    n = len(rows)
    if not 0 < n <= total or len({g["gid"] for g in rows}) != n:
        raise ValueError("Missing or duplicate group observations")
    if any(g["y"] not in (0, 1) or not 0 < g["Market"] < 1 for g in rows):
        raise ValueError("Invalid outcome or market")
    observed = sum(g["y"] for g in rows)/n
    market = fsum(g["Market"] for g in rows)/n
    result = dict(games=n, total=total, dates=len({g["day"] for g in rows}),
                  weeks=len({g["monday"] for g in rows}), fallbacks=sum(g["fallback"] for g in rows),
                  observed=observed, market=market, residual=observed-market)
    for model in MODELS:
        col = "Day0_"+model
        delta = float(fit[model+"_offset"])
        if not all(0 < g[col] < 1 and abs(g[col]-g["Market"]-delta) < 1e-7 for g in rows):
            raise ValueError("Forecast does not match archived offset")
        result[model+"_offset"] = delta
        result[model+"_error"] = fsum(g[col]-g["y"] for g in rows)/n
        gap = fsum((g[col]-g["y"])**2-(g["Market"]-g["y"])**2 for g in rows)
        result[model+"_gap"] = gap/n
        result[model+"_contribution"] = gap/total
    return result


def tables(name, digest):
    return csv.DictReader(pinned(name, digest).decode().splitlines())


def reports(root, db, downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pinned("../../decisions/2027-01-01-nhl-joint-direction.md", PLAN)
    fits = {(int(r["year"]), r["segment"]): r for r in tables("day0_window_groups.csv", FITS)
            if r["market"] == "ML" and r["side"] == "home"}
    prior = {(int(r["season_end"]), r["sample"], r["omitted_monday"],
              r["short_direction"], r["expanded_direction"]): r
             for f, h in PREVIOUS.items() for r in tables(f, h) if r["status"] == "OBSERVED"}
    assert len(fits) == 8 and len(prior) == 348
    source = [r for r in original(downloads)[2] if key(r)[1:] == ("ML", "home")]
    groups = {key(r)[0]: r["segment"] for r in source}
    assert len(groups) == len(source) == 2622 and set(groups.values()) == set(GROUPS)
    summary, cuts = [], []
    for year in (2024, 2025):
        games = inputs(root, db, downloads, year)
        for g in games:
            g["segment"] = groups.pop(g["gid"])
        weeks = sorted({g["monday"] for g in games})
        assert len(weeks) == 28
        for sample in ("full", "retained"):
            for omit in ["", *weeks]:
                kept = [g for g in games if g["monday"] != omit and (sample == "full" or not g["fallback"])]
                parts = {}
                for name in GROUPS:
                    rows = [g for g in kept if g["segment"] == name]
                    r = measure(rows, fits[year, name], len(kept))
                    if sample == "full" and not omit:
                        assert len(rows) == int(fits[year, name]["verified_sides"])
                    direction = tuple("above" if r[m+"_offset"] > 0 else "below" if r[m+"_offset"] < 0
                                      else "equal" for m in MODELS)
                    parts.setdefault(direction, []).append(r)
                    (cuts if omit else summary).append(dict(season_end=year, fit_through=year-1,
                        sample=sample, omitted_monday=omit, segment=name, **r))
                assert len(parts["above", "above"]) == 2
                for direction, rows in parts.items():
                    ref = prior.pop((year, sample, omit, *direction))
                    assert sum(r["games"] for r in rows) == int(ref["games"])
                    for m in MODELS:
                        k = m+"_contribution"
                        assert abs(fsum(r[k] for r in rows)-float(ref[k])) < 1e-12
    assert not prior and not groups and len(summary) == 16 and len(cuts) == 448
    return {"home_offsets": render(summary), "home_offsets_weeks": render(cuts)}


if __name__ == "__main__":
    for name, body in reports(*map(Path, sys.argv[1:])).items():
        write_once(name, body)
