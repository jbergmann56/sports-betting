"""Compare historical home moneylines on dates with both start groups priced."""
from collections import defaultdict
from math import fsum

from ml_start_groups import HERE, MODELS, ROLES, local, sample, schedule, score, table

PLAN = "ec9deeff168f9d5d8a68ced8714ef2c45240a270f98f18214d1c84c2397ea2fb"
SCHEDULE = "727bd8b32f8e38233c3afaae25e840be0a63bb94e1253436a30634e40a10b5a1"
GROUPS = ("first", "later")
METRICS = ("brier", "loss")


def compare_day(games, model):
    if not games or len(games) != len({r["game"] for r in games}):
        raise ValueError("Expected distinct games on one date")
    if any(g["group"] not in GROUPS for g in games):
        raise ValueError("Unclassified scheduled start")
    out = {}
    for k in ("season", "date", "phase", "week", "block"):
        out[k], = {r[k] for r in games}
    out["role"], out["fit_through"] = ROLES[out["season"]]
    out["model"] = model
    groups = {k: [g for g in games if g["group"] == k] for k in GROUPS}
    out.update({k+"_n": len(v) for k, v in groups.items()})
    missing = [k for k, v in groups.items() if not v]
    out["status"] = "MISSING_"+missing[0].upper() if missing else "MATCHED"
    values = {k: score(v, model) for k, v in groups.items() if v}
    for metric in METRICS:
        for k in GROUPS:
            out[k+"_"+metric] = values[k]["delta_"+metric] if k in values else ""
        out["gap_"+metric] = "" if missing else out["first_"+metric]-out["later_"+metric]
    return out


def summarize(days, kind="none", omit=""):
    if kind not in ("none", "week", "block") or bool(omit) != (kind != "none"):
        raise ValueError("Invalid omission")
    if omit and omit not in {r[kind] for r in days}:
        raise ValueError("Unknown omission")
    if any(r["status"] != "MATCHED" for r in days):
        raise ValueError("Require prices in both groups")
    kept = [r for r in days if not omit or r[kind] != omit]
    n = len(kept)
    if not n or len({r["date"] for r in days}) != len(days):
        raise ValueError("Expected unique dates and a nonempty sample")
    out = {}
    for key in ("season", "role", "fit_through", "model"):
        out[key], = {r[key] for r in days}
    out.update(cut=kind, omitted=omit, dates=n, playoffs=sum(r["phase"] == "P" for r in kept),
               weeks=len({r["week"] for r in kept}), blocks=len({r["block"] for r in kept}))
    for k in GROUPS:
        out[k+"_n"] = sum(r[k+"_n"] for r in kept)
    for m in METRICS:
        for k in ("first", "later", "gap"):
            key = k+"_"+m
            out[key] = fsum(r[key] for r in kept)/n
        assert abs(out["first_"+m]-out["later_"+m]-out["gap_"+m]) < 1e-12
        gaps = [r["gap_"+m] for r in kept]
        out["favor_first_"+m] = sum(x < 0 for x in gaps)
        out["favor_later_"+m] = sum(x > 0 for x in gaps)
        out["ties_"+m] = gaps.count(0)
    return out


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2027-01-01-nhl-ml-start-groups.md", PLAN)
    games = sample(root)
    ledger = schedule(root, games)
    assert table(ledger).encode() == local(HERE/"ml_start_groups_schedule.csv", SCHEDULE)
    daily = defaultdict(list)
    for g in games:
        daily[g["date"]].append(g)
    assert len(daily) == 30
    summary, cuts, detail = [], [], []
    for season, expected in (("2023-24", 8), ("2024-25", 11)):
        for model in MODELS:
            rows = [compare_day(group, model) for _, group in sorted(daily.items())
                    if group[0]["season"] == season]
            detail.extend(rows)
            matched = [r for r in rows if r["status"] == "MATCHED"]
            assert len(matched) == expected
            summary.append(summarize(matched))
            for kind in ("week", "block"):
                cuts.extend(summarize(matched, kind, x) for x in sorted({r[kind] for r in matched}))
    assert len(detail) == 90 and sum(r["first_n"]+r["later_n"] for r in detail) == 163*3
    return {"ml_matched_starts": table(summary), "ml_matched_starts_days": table(detail),
            "ml_matched_starts_cuts": table(cuts)}
