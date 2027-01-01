"""Historical home moneylines by the first scheduled instant on a complete NHL date."""
from collections import defaultdict
from datetime import date, datetime, timedelta
from math import fsum

from ml_pair_coverage import (CONTRACTS, HERE, MARKET, MODELS, ROLES, local, mean_loss,
                              records, sample, table)
from ml_rate_coverage import MASTER, MASTER_ZIP, ZipFile, pin

PLAN = "ea37d3674b2fb9241a66e980a11e21b9fa1eb4a24d65f060baf878da43285271"
SIZES = "544a2bf3da0d1f7dbbe09181633bd2293283e9077191b26dbdbb563238f8c546"
BRIER = "8fa232299b2ffe041b50b1de50a96f47f49970486be937c070c58a8a2e38c7d2"
LOSS = "48baadc5139c71722057ca2a5f713982c0c4c712ba25935c4eb290fc3b67994e"


def classify(rows):
    if not rows or len({r["date"] for r in rows}) != 1:
        raise ValueError("Expected one full league date")
    if len(rows) != len({r["game_id"] for r in rows}):
        raise ValueError("Duplicate physical ID")
    times = {}
    for r in rows:
        if not r["start_time_utc"]:
            return {g["game_id"]: "unknown" for g in rows}
        t = datetime.fromisoformat(r["start_time_utc"])
        if t.utcoffset() is None:
            raise ValueError("Start lacks UTC offset")
        times[r["game_id"]] = t
    first = min(times.values())
    return {gid: "first" if t == first else "later" for gid, t in times.items()}


def schedule(root, games):
    path = root/"NHL_RESEARCH_20261205_RECOVERED"/"NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    with ZipFile(path) as z:
        pin(path.read_bytes(), MASTER_ZIP)
        name, = [n for n in z.namelist() if n.endswith("NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv")]
        master = records(pin(z.read(name), MASTER))
    sizes = {r["date"]: int(r["n"]) for r in records(local(HERE/"ml_rate_coverage_days.csv", SIZES))
             if r["sample"] == "full"}
    prices = {r["game_id"]: r for r in records(local(HERE/"anchor_market_pairs.csv", CONTRACTS))
              if r["market"] == "ML"}
    matched = {g["game"]: g for g in games}
    assert matched.keys() == prices.keys() and len(prices) == len(games) == 163
    days = {g["date"] for g in games}
    slates = defaultdict(list)
    for r in master:
        if r["date"] in days:
            slates[r["date"]].append(r)
    assert len(days) == len(slates) == 30
    ledger = []
    for day, rows in sorted(slates.items()):
        assert len(rows) == sizes[day]
        groups = classify(rows)
        for r in rows:
            gid = r["game_id"]
            q = prices.pop(gid, None)
            label = groups[gid]
            ledger.append(dict(date=day, game_id=gid, away=r["away_abbr"], home=r["home_abbr"],
                               season=r["season_label"], role=r["validation_role"], phase=r["game_type"],
                               start_utc=r["start_time_utc"], group=label, verified=int(q is not None)))
            if q is None:
                continue
            for a, b in (("date", "date"), ("season", "season_label"), ("away", "away_abbr"),
                         ("home", "home_abbr"), ("observed", "home_win"), ("role", "validation_role"),
                         ("phase", "game_type"), ("start_utc", "start_time_utc")):
                assert q[a] == r[b]
            d = date.fromisoformat(day)
            assert (d-timedelta(days=d.weekday())).isoformat() == q["week"]
            assert q["feature_before"] == day and (d-date.fromisoformat(q["through"])).days >= 7
            assert q["forecast_issuance"] == "UNVERIFIED"
            matched[gid].update(group=label, phase=q["phase"])
    assert not prices and len(ledger) == len({r["game_id"] for r in ledger}) == 202
    return ledger


def score(games, model):
    n = len(games)
    out = dict(n=n, dates=len({g["date"] for g in games}), weeks=len({g["week"] for g in games}),
               playoffs=sum(g["phase"] == "P" for g in games), wins=sum(g["won"] for g in games))
    if not n:
        raise ValueError("No eligible games")
    for name, key in (("model", model), ("market", MARKET)):
        diffs = [g[key]-g["won"] for g in games]
        out[name+"_bias"] = fsum(diffs)/n
        out[name+"_brier"] = fsum(x*x for x in diffs)/n
        out[name+"_loss"] = mean_loss(games, key)
    for k in ("brier", "loss"):
        out["delta_"+k] = out["model_"+k]-out["market_"+k]
    return out


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-31-nhl-gs-later-only.md", PLAN)
    games = sample(root)
    ledger = schedule(root, games)
    refs = [{(r["season"], r["model"]): r for r in records(local(HERE/f, digest))
             if r["sample"] == "all"} for f, digest in (("ml_brier_parts.csv", BRIER),
                                                        ("ml_pair_coverage.csv", LOSS))]
    base, cuts = [], []
    for season, (role, fit) in ROLES.items():
        cohort = [g for g in games if g["season"] == season]
        assert all(g["group"] in ("first", "later") for g in cohort)
        omissions = [("none", "")]
        for kind in ("week", "block"):
            omissions.extend((kind, x) for x in sorted({g[kind] for g in cohort}))
        for kind, omit in omissions:
            kept = [g for g in cohort if not omit or g[kind] != omit]
            for model in MODELS:
                total = score(kept, model)
                if not omit:
                    for k, ref in zip(("brier", "loss"), refs, strict=True):
                        for src in ("model", "market"):
                            field = src+"_"+k
                            assert abs(total[field]-float(ref[season, model][field])) < 1e-12
                rows = []
                for label in ("first", "later"):
                    sub = [g for g in kept if g["group"] == label]
                    rows.append(dict(season=season, role=role, fit_through=fit, group=label, model=model,
                                     cut=kind, omitted=omit, **score(sub, model)))
                for key in ("delta_brier", "delta_loss", "model_bias", "market_bias"):
                    assert abs(fsum(r["n"]*r[key] for r in rows)/len(kept)-total[key]) < 1e-12
                (cuts if omit else base).extend(rows)
    assert len(base) == 12 and len(cuts) == 6*(19+18)
    return {"ml_start_groups": table(base), "ml_start_groups_cuts": table(cuts),
            "ml_start_groups_schedule": table(ledger)}
