"""Compare equal team and equal game weights on a fixed, graded ML panel."""
from collections import Counter
from hashlib import sha256
from math import fsum, isclose
from statistics import mean

from ml_disjoint import PANEL, sa


def weights(games):
    if not games or any(len(set(pair)) != 2 or len(pair) != 2 for pair in games.values()):
        raise ValueError("Two distinct teams required per game")
    counts = Counter(t for pair in games.values() for t in pair)
    w = {k: sum(1/counts[t] for t in pair)/len(counts) for k, pair in games.items()}
    assert isclose(fsum(w.values()), 1, abs_tol=1e-15, rel_tol=0)
    return w


def compute(rows):
    if sha256(sa.render(rows).encode()).hexdigest() != PANEL:
        raise ValueError("Historical edition changed")
    day = sa.hb.DAY
    panel = {(r["game_id"], r["model"]): r for r in rows}
    games = {k: (r["away"], r["home"]) for (k, m), r in panel.items() if m == day}
    w = weights(games)
    teams = sorted({t for pair in games.values() for t in pair})
    results, detail = [], []
    for model in sa.hb.SCORES:
        if model == day:
            continue
        for metric in ("away_brier", "away_log"):
            gap = {k: panel[k, model][metric]-panel[k, day][metric] for k in games}
            team_means = []
            for team in teams:
                ids = sorted(k for k in games if team in games[k])
                value = mean(gap[k] for k in ids)
                team_means.append(value)
                detail.append(dict(model=model, metric=metric, team=team, ids="|".join(ids),
                                   games=len(ids), gap=value))
            base, balanced = mean(gap.values()), mean(team_means)
            assert abs(balanced-fsum(w[k]*gap[k] for k in games)) < 1e-14
            results.append(dict(model=model, metric=metric, games=len(games), teams=len(teams),
                                equal_games=base, equal_teams=balanced, shift=balanced-base,
                                reversal=int(base*balanced < 0)))
    return detail, results


def reproduce(root):
    detail, results = compute(sa.audit(root)[0])
    sa.write_once("ml_team_weights", sa.render(detail))
    sa.write_once("ml_team_weights_summary", sa.render(results))
