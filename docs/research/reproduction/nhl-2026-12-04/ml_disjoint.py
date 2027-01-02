"""Exhaustive team-disjoint sensitivity on a fixed historical ML panel."""
from hashlib import sha256
from statistics import mean

import side_audit as sa

PANEL = "b29bb3b96c3c2db9ce8be14560a05a86f9984f776d26d37d9f935c0407bad236"


def largest(games):
    """Retain all maximum-cardinality sets using only IDs and teams."""
    if not games or any(len(set(pair)) != 2 for pair in games.values()):
        raise ValueError("Need a nonempty schedule with two teams per game")
    best = []
    keys = sorted(games)

    def visit(i, used, chosen):
        if best and len(chosen) + len(keys) - i < len(best[0]):
            return
        if i == len(keys):
            if best and len(chosen) > len(best[0]):
                best.clear()
            best.append(chosen)
            return
        k = keys[i]
        if used.isdisjoint(games[k]):
            visit(i+1, used.union(games[k]), chosen+(k,))
        visit(i+1, used, chosen)

    visit(0, set(), ())
    return best


def compute(rows):
    if sha256(sa.render(rows).encode()).hexdigest() != PANEL:
        raise ValueError("Changed historical panel")
    panel = {(r["game_id"], r["model"]): r for r in rows}
    day = sa.hb.DAY
    games = {k: v for (k, m), v in panel.items() if m == day}
    samples = largest({k: (v["away"], v["home"]) for k, v in games.items()})
    details, results = [], []
    for model in sa.hb.SCORES:
        if model == day:
            continue
        for metric in ("away_brier", "away_log"):
            delta = {k: panel[k, model][metric]-g[metric] for k, g in games.items()}
            full = mean(delta.values())
            gaps = []
            for group in samples:
                gap = mean(delta[k] for k in group)
                gaps.append(gap)
                details.append(dict(model=model, metric=metric, ids="|".join(group),
                                    games=len(group), dates=len({games[k]["day"] for k in group}),
                                    gap=gap))
            results.append(dict(model=model, metric=metric, full=full, sets=len(samples),
                                games=len(samples[0]), low=min(gaps), high=max(gaps),
                                reversals=sum(g*full < 0 for g in gaps), ties=gaps.count(0)))
    exposure = [dict(game_id=k, day=v["day"], away=v["away"], home=v["home"],
                     appearances=sum(k in group for group in samples), sets=len(samples))
                for k, v in games.items()]
    return details, results, exposure


def reproduce(root):
    rows, _ = sa.audit(root)
    for suffix, values in zip(("", "_summary", "_exposure"), compute(rows), strict=True):
        sa.write_once("ml_disjoint"+suffix, sa.render(values))
