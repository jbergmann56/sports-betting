"""Historical moneyline sensitivity to equal weighting of linked dates."""
from collections import defaultdict
from statistics import mean

import ml_capture_timing as timing
import ml_matched_starts as matched
from ml_start_groups import HERE, local, records, table

PLAN = "608b03944612603bdba6ad65d16f2415ac7ad1f10bb29598ac5a2fb313d21a1a"
CLOCKS = "7b8df4725f3df1d9b4cb770beb5c93e533d2703343c191657dc24e37da150c86"
DATES = "4d1064475e05149e459c0336446a698c625cb20e0b6d0f03257fec30b2be5d83"
BASE = "0bed8e55a88dbc0ad011e20479883e22a3aa154738f8e82bcdb6baf56e3e18e6"


def components(games):
    """Keep each date intact, joining dates transitively on response SHA-256."""
    index, sources = defaultdict(set), defaultdict(set)
    seen = set()
    for r in games:
        day, response = r["date"], r["response_sha256"]
        if not day or not response or not r["game_id"] or r["game_id"] in seen:
            raise ValueError("Missing date or source, or duplicate physical ID")
        seen.add(r["game_id"])
        index[response].add(day)
        sources[day].add(response)
    remaining = set(sources)
    result = []
    while remaining:
        pending = [min(remaining)]
        dates = set()
        while pending:
            day = pending.pop()
            if day in dates:
                continue
            dates.add(day)
            remaining.remove(day)
            for response in sources[day]:
                pending.extend(index[response]-dates)
        rows = [g for g in games if g["date"] in dates]
        season, = {g["season"] for g in rows}
        hashes = sorted({g["response_sha256"] for g in rows})
        result.append(dict(season=season, component=min(dates), members="|".join(sorted(dates)),
                           dates=len(dates), games=len(rows), responses=len(hashes),
                           response_sha256="|".join(hashes)))
    return result


def compare(groups, days, omitted=""):
    if omitted and omitted not in {g["component"] for g in groups}:
        raise ValueError("Unknown component")
    selected = [g for g in groups if g["component"] != omitted]
    if not selected:
        raise ValueError("Empty comparison")
    members = [g["members"].split("|") for g in selected]
    dates = [day for group in members for day in group]
    if len(set(dates)) != len(dates):
        raise ValueError("Overlapping dates")
    result = dict(omitted=omitted, components=len(selected), dates=len(dates),
                  games=sum(g["games"] for g in selected))
    for metric in ("brier", "loss"):
        for side in ("first", "later", "gap"):
            key = side+"_"+metric
            values = [[float(days[d][key]) for d in group] for group in members]
            result["date_"+key] = mean(x for group in values for x in group)
            result["component_"+key] = mean(mean(group) for group in values)
        for method in ("date_", "component_"):
            assert abs(result[method+"first_"+metric]-result[method+"later_"+metric]-
                       result[method+"gap_"+metric]) < 1e-12
        a, b = (result[m+"_gap_"+metric] for m in ("date", "component"))
        result["change_"+metric] = b-a
        result["reversal_"+metric] = int(a*b < 0)
    return result


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2027-01-01-nhl-ml-capture-timing.md", PLAN)
    previous = matched.reports(root)
    previous.update(timing.reports(root))
    def verified(name, digest):
        data = local(HERE/(name+".csv"), digest)
        assert previous[name].encode() == data
        return records(data)
    games = verified("ml_capture_timing_games", CLOCKS)
    detail = verified("ml_matched_starts_days", DATES)
    refs = verified("ml_matched_starts", BASE)
    groups = components(games)
    assert len(groups) == 17 and sum(g["dates"] for g in groups) == 19
    assert sum(g["games"] for g in groups) == len(games) == 133
    full, cuts = [], []
    for ref in refs:
        keys = {k: ref[k] for k in ("season", "role", "fit_through", "model")}
        selected = [g for g in groups if g["season"] == ref["season"]]
        days = {r["date"]: r for r in detail if r["status"] == "MATCHED"
                and all(r[k] == v for k, v in keys.items())}
        assert set(days) == {d for g in selected for d in g["members"].split("|")}
        for d, row in days.items():
            for side in ("first", "later"):
                assert sum(g["date"] == d and g["group"] == side for g in games) == int(row[side+"_n"])
        base = compare(selected, days)
        for metric in ("brier", "loss"):
            assert abs(base["date_gap_"+metric]-float(ref["gap_"+metric])) < 1e-12
        full.append(dict(**keys, **base))
        for g in selected:
            cut = compare(selected, days, g["component"])
            assert cut["games"]+g["games"] == base["games"]
            assert cut["dates"]+g["dates"] == base["dates"]
            for method in ("component", "date"):
                for metric in ("brier", "loss"):
                    key = method+"_gap_"+metric
                    cut["flip_"+key] = int(cut[key]*base[key] < 0)
            cuts.append(dict(**keys, **cut))
    assert len(full) == 6 and len(cuts) == 51
    return {"ml_shared_responses": table(full), "ml_shared_responses_groups": table(groups),
            "ml_shared_responses_cuts": table(cuts)}
