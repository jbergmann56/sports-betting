"""Paired deletion diagnostics for the previously graded Dec 19-21 ML panel."""
from collections import Counter, defaultdict
from statistics import mean

import side_audit
from historical_brier import DAY, SCORES
from momentum_editions import render
from november_linkage import write_once
from publisher_ranks import pinned

PLAN = "3cf5233fbd9e03f002cd569d50d10f6e771eb3fdfaa8b11b1cf8d73b48d6d9b1"
INPUTS = {
    "side_audit.csv": "b29bb3b96c3c2db9ce8be14560a05a86f9984f776d26d37d9f935c0407bad236",
    "side_audit_scores.csv": "d114cc2ea7057c525d19a169304cc41252c2ab7af692c79a7360723d15955aee",
}


def groups(rows):
    games, teams = defaultdict(dict), defaultdict(set)
    for row in rows:
        key, model = row["game_id"], row["model"]
        if not key or model in games[key] or row["away"] == row["home"]:
            raise ValueError("Invalid event or duplicate forecast")
        games[key][model] = row
        for team in (row["away"], row["home"]):
            teams[team].add(key)
    for forecasts in games.values():
        if forecasts.keys() != SCORES.keys():
            raise ValueError("Incomplete model set")
        for field in ("day", "away", "home", "home_won", "start"):
            if len({r[field] for r in forecasts.values()}) != 1:
                raise ValueError("Inconsistent game identity or result")
    return games, teams


def compare(values, omitted):
    if not omitted or not set(omitted) < values.keys():
        raise ValueError("Need known games and a nonempty retained sample")
    full = mean(values.values())
    after = mean(x for k, x in values.items() if k not in omitted)
    return dict(full=full, retained=after, change=after-full,
                reversal=int(full*after < 0), tie=int(after == 0))


def analyze(rows):
    games, teams = groups(rows)
    assert len(games) == 22 and "2026020577" not in games
    assert Counter(g[DAY]["day"] for g in games.values()) == {
        "2026-12-19": 9, "2026-12-20": 8, "2026-12-21": 5}
    details, summary = [], []
    for model in SCORES:
        if model == DAY:
            continue
        for metric in ("away_brier", "away_log"):
            diffs = {k: g[model][metric]-g[DAY][metric] for k, g in games.items()}
            for unit, cuts in (("game", {k: {k} for k in games}), ("team", teams)):
                batch = []
                for label, removed in sorted(cuts.items()):
                    batch.append(dict(model=model, metric=metric, unit=unit, omit=label,
                                      removed="|".join(sorted(removed)), n=len(games)-len(removed),
                                      **compare(diffs, removed)))
                details.extend(batch)
                extreme = max(abs(r["change"]) for r in batch)
                summary.append(dict(model=model, metric=metric, unit=unit, full=batch[0]["full"],
                                    cuts=len(batch), distinct=len({r["removed"] for r in batch}),
                                    reversals=sum(r["reversal"] for r in batch),
                                    ties=sum(r["tie"] for r in batch),
                                    minimum=min(r["retained"] for r in batch),
                                    maximum=max(r["retained"] for r in batch),
                                    max_absolute_change=extreme,
                                    largest="|".join(r["omit"] for r in batch if abs(r["change"]) == extreme)))
    return details, summary


def replay(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pinned("../../decisions/2027-01-01-nhl-side-audit.md", PLAN)
    pinned("side_audit.py", "a3bafab8bd58702d2ce4f8ab944b3c27ec195d2021b31dc09f6aa764b0d1f492")
    records = side_audit.audit(root)
    for (name, digest), rows in zip(INPUTS.items(), records, strict=True):
        assert pinned(name, digest) == render(rows).encode()
    return analyze(records[0])


if __name__ == "__main__":
    import sys
    from pathlib import Path
    cuts, results = replay(Path(sys.argv[1]))
    write_once("ml_omissions", render(cuts))
    write_once("ml_omissions_summary", render(results))
