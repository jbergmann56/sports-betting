"""Explain game minus date weighting in the locked historical home ML samples."""
from collections import defaultdict
from math import fsum, isfinite
from pathlib import Path
import sys

from ml_rate_coverage import (HERE, GROUPS, ROLES, local, records, reports as prior,
                              table, write_once)

PLAN = "08822688edeffe1ce37fd81dbbae8cd2ce224e8aeb942d18ec9c68e6179b4c5b"
PINS = {
    "ml_rate_coverage": "a68dbc236455ed4e48122f881218585cbf726c3de487f477969c92984133af3b",
    "ml_rate_coverage_weeks": "5681299268ddce27de4474bcfb17a6eba3bfae831e4dc6e660e5b22125abf3a7",
    "ml_rate_coverage_days": "544a2bf3da0d1f7dbbe09181633bd2293283e9077191b26dbdbb563238f8c546",
}
METRICS = ("anchor_bias", "brier_gap", "log_loss_gap")


def decompose(values, counts, sizes):
    d = len(values)
    assert d and len(counts) == len(sizes) == d and all(isfinite(v) for v in values)
    assert all(type(n) is type(s) is int and 0 < n <= s <= 16 for n, s in zip(counts, sizes))
    total = sum(counts)
    avg = fsum(values)/d
    game = fsum(v*n for v, n in zip(values, counts))/total

    def contribution(freq):
        mean = sum(freq)/d
        return fsum((v-avg)*(n-mean) for v, n in zip(values, freq))/total

    net = contribution(counts)
    slate = contribution(sizes)
    missing = -contribution([s-n for s, n in zip(sizes, counts)])
    assert abs(net-slate-missing) < 1e-12 and abs(net-game+avg) < 1e-12
    return dict(date_score=avg, game_score=game, change=net,
                slate_contribution=slate, missing_contribution=missing)


def prepare(day_rows):
    sizes = {(r["season"], r["date"]): (int(r["n"]), r["week"])
             for r in day_rows if r["sample"] == "full"}
    grouped = defaultdict(dict)
    for r in day_rows:
        season, sample, day = r["season"], r["sample"], r["date"]
        size, week = sizes[season, day]
        n = int(r["n"])
        assert r["week"] == week and 0 < n <= size <= 16
        assert sample in GROUPS and (n == size or sample == "verified")
        days = grouped[season, sample]
        assert day not in days
        days[day] = dict(date=day, week=week, n=n, size=size, anchor_bias=float(r["anchor_bias"]),
                         brier_gap=float(r["anchor_brier"])-float(r["rate_brier"]),
                         log_loss_gap=float(r["anchor_log_loss"])-float(r["rate_log_loss"]))
    for season in {s for s, day in sizes}:
        full, covered, other, verified = [grouped[season, k].keys() for k in GROUPS]
        assert covered == verified and not covered & other and full == covered | other
    return grouped


def evaluate(days, metric):
    return decompose([r[metric] for r in days], [r["n"] for r in days], [r["size"] for r in days])


def exact_sizes(days):
    rows = []
    for size in range(1, 17):
        subset = [r for r in days if r["size"] == size]
        n = sum(r["n"] for r in subset)
        row = dict(slate_size=size, dates=len(subset), games=n,
                   physical_games=size*len(subset), missing=size*len(subset)-n)
        for metric in METRICS:
            parts = evaluate(subset, metric) if subset else {}
            for key in ("date_score", "game_score"):
                row[metric+"_"+key] = parts.get(key, "")
        rows.append(row)
    assert sum(x["dates"] for x in rows) == len(days)
    return rows


def reports(root):
    local(HERE/"../../decisions/2026-12-31-nhl-ml-rate-coverage-results.md", PLAN)
    previous = prior(root)
    data = []
    for name, digest in PINS.items():
        rows = records(local(HERE/(name+".csv"), digest))
        assert rows == records(previous[name].encode())
        data.append(rows)
    base, omissions, details = data
    refs = {(r["season"], r["sample"], r.get("omitted", ""), r["weight"]): r
            for r in base+omissions}
    assert len(refs) == 616
    grouped = prepare(details)
    summary, cuts, sizes = [], [], []
    for season in ROLES:
        weeks = sorted({d["week"] for d in grouped[season, "full"].values()})
        for sample in GROUPS:
            days = list(grouped[season, sample].values())
            keys = dict(season=season, sample=sample)
            sizes.extend({**keys, **x} for x in exact_sizes(days))
            by_metric = defaultdict(list)
            for omit in [""]+weeks:
                keep = [r for r in days if r["week"] != omit]
                n = sum(r["n"] for r in keep)
                physical = sum(r["size"] for r in keep)
                targets = {w: refs.pop((season, sample, omit, w)) for w in ("date", "game")}
                for metric in METRICS:
                    result = evaluate(keep, metric)
                    for w, ref in targets.items():
                        assert int(ref["games"]) == n and int(ref["dates"]) == len(keep)
                        assert abs(float(ref[metric])-result[w+"_score"]) < 1e-12
                    row = dict(**keys, metric=metric, omitted=omit, games=n, dates=len(keep),
                               physical_games=physical, missing=physical-n, **result)
                    by_metric[metric].append(row)
            for rows in by_metric.values():
                main, others = rows[0], rows[1:]
                changed = [r for r in others if r["dates"] < main["dates"]]
                assert sum(main["games"]-r["games"] for r in changed) == main["games"]
                main["weeks"] = len(changed)
                for k in ("change", "slate_contribution", "missing_contribution"):
                    values = [r[k] for r in changed]
                    main[k+"_min"], main[k+"_max"] = min(values), max(values)
                summary.append(main)
                cuts.extend(others)
    assert not refs
    return {"ml_slate_size": table(summary), "ml_slate_size_weeks": table(cuts),
            "ml_slate_size_counts": table(sizes)}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[2] == "--save")
    for name, body in reports(Path(sys.argv[1])).items():
        print(name, len(body.splitlines())-1)
        if len(sys.argv) == 3:
            write_once(name, body)
