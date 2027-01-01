"""Cross-game historical error products. No inference about stakes or joint scenarios."""
from collections import defaultdict
from itertools import combinations
from statistics import mean

from ml_shared_responses import CLOCKS, HERE, components, local, records, table, timing
from ml_start_groups import CONTRACTS

PLAN = "a7f57eb37044b2c504835812e947e89c7464eaca5532d388d11d4d28ee912676"
LINKS = "773b7b5da1b5a616e8209fadddfa74b30459244b2f64687aa09417caa78a74ef"
SOURCES = ("anchor", "market_fair")


def prepare(root):
    local(HERE/"../../decisions/2027-01-01-nhl-ml-shared-responses.md", PLAN)
    body = local(HERE/"ml_capture_timing_games.csv", CLOCKS)
    assert timing.reports(root)["ml_capture_timing_games"].encode() == body
    games = records(body)
    links = components(games)
    assert table(links).encode() == local(HERE/"ml_shared_responses_groups.csv", LINKS)
    membership = {d: g["component"] for g in links for d in g["members"].split("|")}
    contracts = {r["game_id"]: r for r in records(local(HERE/"anchor_market_pairs.csv", CONTRACTS))
                 if r["market"] == "ML" and r["date"] in membership}
    for g in games:
        r = contracts.pop(g["game_id"])
        assert all(r[k] == g[k] for k in ("date", "season", "role", "response_sha256",
                                          "event_id", "price_id", "other_price_id", "capture_utc"))
        assert r["side"] == "H" and r["observed"] in ("0", "1")
        assert all(0 < float(r[k]) < 1 for k in SOURCES)
        g.update(component=membership[g["date"]], fit_through=r["fit_through"])
        g.update({k: int(r["observed"])-float(r[k]) for k in SOURCES})
    assert not contracts and len(games) == 133
    return games


def evaluate(games, omitted=""):
    if len(games) != len({g["game_id"] for g in games}):
        raise ValueError("Duplicate game")
    if omitted and not any(g["component"] == omitted for g in games):
        raise ValueError("Unknown component")
    kept = [g for g in games if g["component"] != omitted]
    buckets, dates = defaultdict(list), defaultdict(list)
    for g in kept:
        if not g["response_sha256"]:
            raise ValueError("Missing capture identity")
        buckets[g["date"], g["response_sha256"]].append(g)
        dates[g["date"]].append(g)
    pairs = defaultdict(list)
    eligible = []
    for (day, _), group in buckets.items():
        if len(group) > 1:
            eligible.extend(group)
            pairs[day].extend(combinations(group, 2))
    if not eligible:
        raise ValueError("No paired games")
    result = {}
    for k in ("season", "role", "fit_through"):
        result[k], = {g[k] for g in kept}
    result.update(omitted=omitted, games=len(kept), eligible=len(eligible), unpaired=len(kept)-len(eligible),
                  dates=len(pairs), groups=len({g["component"] for g in eligible}),
                  pairs=sum(map(len, pairs.values())))
    centers = {k: mean(g[k] for g in eligible) for k in SOURCES}
    result.update({k+"_mean_error": v for k, v in centers.items()})
    ledger = []
    for day, group in sorted(dates.items()):
        component, = {g["component"] for g in group}
        phase, = {g["phase"] for g in group}
        unpaired = sorted(g["game_id"] for g in group if len(buckets[day, g["response_sha256"]]) == 1)
        day_pairs = pairs.get(day, [])
        row = dict(season=result["season"], date=day, component=component, phase=phase,
                   games=len(group), unpaired="|".join(unpaired), pairs=len(day_pairs))
        for k in SOURCES:
            for kind, center in (("raw", 0), ("centered", centers[k])):
                values = [(a[k]-center)*(b[k]-center) for a, b in day_pairs]
                row[k+"_"+kind] = mean(values) if values else ""
        ledger.append(row)
    for k in SOURCES:
        for kind in ("raw", "centered"):
            key = k+"_"+kind
            linked = defaultdict(list)
            for r in ledger:
                if r["pairs"]:
                    linked[r["component"]].append(r[key])
            result[key+"_date"] = mean(r[key] for r in ledger if r["pairs"])
            result[key+"_linked"] = mean(mean(vals) for vals in linked.values())
    return result, ledger


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    games = prepare(root)
    full, cuts, daily = [], [], []
    for season in ("2023-24", "2024-25"):
        cohort = [g for g in games if g["season"] == season]
        row, days = evaluate(cohort)
        full.append(row)
        daily.extend(days)
        for group in sorted({g["component"] for g in cohort}):
            cuts.append(evaluate(cohort, group)[0])
    assert len(full) == 2 and len(cuts) == 17 and len(daily) == 19
    return {"kelly_cross_game": table(full), "kelly_cross_game_days": table(daily),
            "kelly_cross_game_cuts": table(cuts)}
