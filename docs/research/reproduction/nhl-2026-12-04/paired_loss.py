"""Account for paired Brier loss. No new probabilities, fitting or selection."""
import sys
from math import fsum
from pathlib import Path

from paired_sides import (MODELS, forward, index, inputs, original, pair,
                          pinned, render, tables, write_once)

PLAN = "a339d7ad294cdbd4c7849d8a5f27af47059cf7cb3d93b2777487c3b5605e435a"
PRIOR = {"paired_sides.csv": "41fed327fdafc12c0abbba66f5da8d98da2d923e03e9119a7aa9fedb285037ae",
         "paired_sides_weeks.csv": "bec4c1d49a2e91af9afe3c839664d408b696e9a2157db25b6d8deed188f94e7a"}


def parts(home, away, y, z):
    if y not in (0, 1) or z != 1-y or not (0 < home < 1 and 0 < away < 1):
        raise ValueError("Invalid pair")
    a, b = home-y, away-z
    loss = (a*a+b*b)/2
    total = (a+b)**2/4
    difference = (a-b)**2/4
    assert abs(total-(home+away-1)**2/4) < 1e-14
    assert abs(loss-total-difference) < 1e-14
    return loss, total, difference


def measure(rows, model):
    n = len(rows)
    if not n or len({g["gid"] for g in rows}) != n or model not in MODELS:
        raise ValueError("Missing or repeated games or invalid model")
    def score(name):
        return tuple(fsum(column)/n for column in zip(*(
            parts(g["home_"+name], g["away_"+name], g["home_y"], g["away_y"]) for g in rows)))
    if any(abs(g["home_market"]+g["away_market"]-1) > 1e-12 for g in rows):
        raise ValueError("Noncomplementary benchmark")
    loss, total, difference = score(model)
    market, base_sum, base_difference = score("market")
    assert base_sum < 1e-24
    gap = loss-market
    relative = difference-base_difference
    assert abs(gap-total-relative) < 1e-12
    return dict(model=model, games=n, dates=len({g["day"] for g in rows}),
                weeks=len({g["monday"] for g in rows}), fallbacks=sum(g["fallback"] for g in rows),
                paired_loss=loss, market=market, sum_component=total, difference_component=difference,
                paired_gap=gap, difference_gap=relative)


def reports(root, db, downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pinned("../../decisions/2027-01-01-nhl-paired-sides.md", PLAN)
    prior = {(int(r["season_end"]), r["model"], r["sample"], r["omitted_monday"]): r
             for file, digest in PRIOR.items() for r in tables(file, digest) if r["home_group"] == "all"}
    assert len(prior) == 232
    predictions = dict(short=index(original(downloads)[2]),
                       expanded=index(forward.inputs(db, downloads, root/"NHL_RESEARCH_20261205_RECOVERED")[2]))
    summary, cuts = [], []
    for year in (2024, 2025):
        games = [pair(g, predictions) for g in inputs(root, db, downloads, year)]
        weeks = sorted({g["monday"] for g in games})
        assert len(weeks) == 28
        for sample in ("full", "retained"):
            for omit in ["", *weeks]:
                kept = [g for g in games if g["monday"] != omit and (sample == "full" or not g["fallback"])]
                for model in MODELS:
                    row = measure(kept, model)
                    ref = prior.pop((year, model, sample, omit))
                    assert all(row[k] == int(ref[k]) for k in ("games", "dates", "weeks", "fallbacks"))
                    assert abs(row["paired_gap"]-(float(ref["home_gap"])+float(ref["away_gap"]))/2) < 1e-12
                    (cuts if omit else summary).append(dict(season_end=year, fit_through=year-1,
                                                          sample=sample, omitted_monday=omit, **row))
    assert not prior and not any(predictions.values())
    return {"paired_loss": render(summary), "paired_loss_weeks": render(cuts)}


if __name__ == "__main__":
    for name, body in reports(*map(Path, sys.argv[1:])).items():
        write_once(name, body)
