"""Separate changes in daily forecast errors from changes in date weights."""
import csv
import sys
from collections import Counter
from math import fsum
from pathlib import Path

from november_linkage import pin, write_once
from v3_ml_cell_replay import WALK, PINS
from window_variance import MODELS, pinned, render

PLAN = "61944b03ac2b595458d583e9c09bc88c6b8f6b37a69d391e9bd3bec15c81b5d9"
DAYS = "0fbdb9dddb8bf652413d472963e0ad300a30d52c93aece650d10165b0d0ac9d8"
TOTALS = "ff5bc453639d6d7d8bc7a083871c2b2af6639c1b67e0af662ce7746130e7e115"


def contrast(rows, weight, omit=""):
    if weight not in ("date", "game") or not rows:
        raise ValueError("Missing data or invalid weighting")
    if len({r["day"] for r in rows}) != len(rows):
        raise ValueError("Duplicate date")
    if omit and not any(r["day"] == omit and r["before"] > r["after"] for r in rows):
        raise ValueError("Omission must be an affected date")
    kept = [r for r in rows if r["day"] != omit]
    if not kept or any(not 0 < r["after"] <= r["before"] for r in kept):
        raise ValueError("Cannot keep original dates")
    def average(metric, edition):
        w = [1 if weight == "date" else r[edition] for r in kept]
        return fsum(r[metric]*n for r, n in zip(kept, w))/sum(w)
    a = average("original", "before")
    b = average("recomputed", "before")
    c = average("recomputed", "after")
    return dict(weight=weight, omitted=omit, dates=len(kept),
                games=sum(r["before"] for r in kept), retained=sum(r["after"] for r in kept),
                original=a, fixed=b, final=c, error_change=b-a, weight_change=c-b, total_change=c-a)


def reports(folder):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pinned("../../decisions/2027-01-01-nhl-slate-error.md", PLAN)
    daily = list(csv.DictReader(pinned("slate_error_days.csv", DAYS).decode().splitlines()))
    index = {(r["day"], r["sample"], r["model"]): r for r in daily}
    assert len(index) == len(daily) == 2160
    ref = {(r["season_end"], r["sample"], r["model"], r["weight"]): float(r["daily_squared_vs_market"])
           for r in csv.DictReader(pinned("slate_error.csv", TOTALS).decode().splitlines())
           if r["scope"] == "all" and r["model"] != "Market"}
    source = pin((folder/WALK).read_bytes(), PINS[WALK])
    detail, results, affected = [], [], []
    for v in csv.DictReader(source.decode("utf-8-sig").splitlines()):
        if (v["season_end"] not in ("2024", "2025") or v["game_type"] != "R"
                or v["ml_snapshot"] != "opening_fallback"):
            continue
        assert v["feature_cutoff_exclusive"] == v["date"]
        assert int(v["prediction_fit_through_season"]) == int(v["season_end"])-1
        assert v["ml_direct_selected_snapshot_type"] == "opening_fallback"
        detail.append({k: v[k] for k in (
            "season_end", "date", "game_id", "away_abbr", "home_abbr", "validation_role",
            "ml_source", "ml_snapshot", "ml_direct_selected_book", "ml_direct_observation_id",
            "ml_direct_source_page_sha256")})
    assert len(detail) == len({r["game_id"] for r in detail}) == 18
    removed = Counter(r["date"] for r in detail)
    assert len(removed) == 15
    for year in ("2024", "2025"):
        dates = sorted({r["day"] for r in daily if r["season_end"] == year})
        for model in MODELS[1:]:
            groups = []
            for d in dates:
                row = dict(season_end=year, model=model, day=d)
                for sample, count, gap in (("all", "before", "original"),
                                           ("no_opening", "after", "recomputed")):
                    x, y = (index[d, sample, k] for k in (model, "Market"))
                    assert x["games"] == y["games"] and x["fallbacks"] == y["fallbacks"]
                    assert int(x["fallbacks"]) == (removed[d] if sample == "all" else 0)
                    row[count] = int(x["games"])
                    row[gap] = float(x["daily_squared"])-float(y["daily_squared"])
                assert row["before"]-row["after"] == removed[d]
                if removed[d]:
                    affected.append(row)
                else:
                    assert row["original"] == row["recomputed"]
                groups.append(row)
            for weight in ("date", "game"):
                for omit in [""]+[d for d in dates if removed[d]]:
                    result = contrast(groups, weight, omit)
                    if not omit:
                        for sample, key in (("all", "original"), ("no_opening", "final")):
                            assert abs(result[key]-ref.pop((year, sample, model, weight))) < 1e-12
                    results.append(dict(season_end=year, model=model, **result))
    assert not ref and len(affected) == 30 and len(results) == 68
    return {"opening_effect": render(results), "opening_effect_dates": render(affected),
            "opening_effect_sources": render(detail)}


if __name__ == "__main__":
    for name, body in reports(Path(sys.argv[1])).items():
        write_once(name, body)
