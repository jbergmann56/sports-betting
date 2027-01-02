"""Read both sides of each archived Day-0 moneyline without repairing either."""
import sys
from math import fsum
from pathlib import Path

import day0_forward as forward
from home_offsets import GROUPS, MODELS, original, pinned, tables, inputs, render, write_once

PLAN = "9740846128aabf202fc8a98a8a9f2d6ddc054de5ca34eb357cc02b159e4c8001"
PREVIOUS = {
    "home_offsets.csv": "04ec11abab4226a5fa206cab23cf9609059489f6f0636e8a6430042c9b79bcf3",
    "home_offsets_weeks.csv": "e139518112ae8ef680aab1bf898020fc1cfae84550fa4e85beeb826f6cebae3f",
}


def index(rows):
    selected = [r for r in rows if r["market"] == "ML" and r["year"] in ("2024", "2025")]
    data = {(r["game_id"], r["side"]): r for r in selected}
    if len(data) != len(selected):
        raise ValueError("Duplicate side")
    return data


def pair(game, predictions):
    g = dict(game)
    for side in ("home", "away"):
        k = (g["gid"], side)
        h, x = (predictions[m].pop(k) for m in MODELS)
        assert h["date"] == x["date"] == str(g["day"])
        assert h["segment"] == x["segment"] and h["segment"] in GROUPS
        for col in ("home", "away", "odds", "outcome", "p_market", "book_source"):
            assert h[col] == x[col]
        g[side] = h["segment"]
        g[side+"_market"] = float(h["p_market"])
        g[side+"_y"] = float(h["outcome"])
        for m, r in zip(MODELS, (h, x), strict=True):
            assert float(r["model_p_push"]) == 0 and int(r["push"]) == 0
            g[side+"_"+m] = float(r["model_p_win"])
            if side == "home":
                assert g[side+"_"+m] == g["Day0_"+m]
        if side == "home":
            teams = h["away"], h["home"]
        else:
            assert teams == (h["away"], h["home"])
    assert g["home_y"] == g["y"] and abs(g["home_market"]-g["Market"]) < 1e-12
    return g


def measure(rows, model):
    if model not in MODELS or not rows or len(rows) != len({g["gid"] for g in rows}):
        raise ValueError("Missing or duplicate pairs")
    for g in rows:
        if (g["home_y"] not in (0, 1) or g["away_y"] != 1-g["home_y"]
                or abs(g["home_market"]+g["away_market"]-1) > 1e-12
                or not all(0 < g[s+"_"+m] < 1 for s in ("home", "away") for m in (model, "market"))):
            raise ValueError("Invalid paired observations")
    n = len(rows)
    errors = [g["home_"+model]+g["away_"+model]-1 for g in rows]
    result = dict(model=model, games=n, dates=len({g["day"] for g in rows}),
                  weeks=len({g["monday"] for g in rows}), fallbacks=sum(g["fallback"] for g in rows),
                  sum_error=fsum(errors)/n, mean_abs=fsum(map(abs, errors))/n, max_abs=max(map(abs, errors)),
                  above=sum(x > 1e-6 for x in errors), below=sum(x < -1e-6 for x in errors))
    for s in ("home", "away"):
        result[s+"_error"] = fsum(g[s+"_"+model]-g[s+"_y"] for g in rows)/n
        result[s+"_gap"] = fsum((g[s+"_"+model]-g[s+"_y"])**2 -
                                (g[s+"_market"]-g[s+"_y"])**2 for g in rows)/n
    assert abs(result["home_error"]+result["away_error"]-result["sum_error"]) < 1e-12
    return result


def reports(root, db, downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pinned("../../decisions/2027-01-01-nhl-home-offsets.md", PLAN)
    prior = {(int(r["season_end"]), r["sample"], r["omitted_monday"], r["segment"]): r
             for name, digest in PREVIOUS.items() for r in tables(name, digest)}
    predictions = dict(short=index(original(downloads)[2]),
                       expanded=index(forward.inputs(db, downloads, root/"NHL_RESEARCH_20261205_RECOVERED")[2]))
    assert len(prior) == 464 and all(len(d) == 5244 for d in predictions.values())
    summary, cuts, mappings = [], [], []
    for year in (2024, 2025):
        games = [pair(g, predictions) for g in inputs(root, db, downloads, year)]
        weeks = sorted({g["monday"] for g in games})
        for sample in ("full", "retained"):
            for omit in ["", *weeks]:
                kept = [g for g in games if g["monday"] != omit and (sample == "full" or not g["fallback"])]
                for home in (*GROUPS, "all"):
                    rows = kept if home == "all" else [g for g in kept if g["home"] == home]
                    ref = prior.pop((year, sample, omit, home)) if home != "all" else None
                    for m in MODELS:
                        row = dict(season_end=year, fit_through=year-1, sample=sample, omitted_monday=omit,
                                   home_group=home, **measure(rows, m))
                        if ref:
                            assert len(rows) == int(ref["games"])
                            for field in ("error", "gap"):
                                assert abs(row["home_"+field]-float(ref[m+"_"+field])) < 1e-12
                        (cuts if omit else summary).append(row)
                        if home == "all":
                            continue
                        pieces = []
                        for away in GROUPS:
                            subset = [g for g in rows if g["away"] == away]
                            if subset:
                                pieces.append(dict(season_end=year, sample=sample, omitted_monday=omit,
                                                   home_group=home, away_group=away, **measure(subset, m)))
                        assert sum(p["games"] for p in pieces) == len(rows)
                        for k in ("home_gap", "away_gap", "sum_error", "mean_abs"):
                            assert abs(fsum(p[k]*p["games"] for p in pieces)/len(rows)-row[k]) < 1e-12
                        mappings.extend(pieces)
    assert not prior and not any(predictions.values())
    return {"paired_sides": render(summary), "paired_sides_weeks": render(cuts),
            "paired_sides_groups": render(mappings)}


if __name__ == "__main__":
    for name, body in reports(*map(Path, sys.argv[1:])).items():
        write_once(name, body)
