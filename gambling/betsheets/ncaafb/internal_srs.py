"""Point-in-time internal SRS for the NCAAFB moneyline gate.

Same arithmetic as the frozen R13 feature engine (`cfb_features.compute`): least squares
on completed FBS-v-FBS regular-season margins, home field 2.5 (0 at neutral sites), a
sum-to-zero constraint row. No game outside `completed` is used. Never fetches data.
Returns the rating after the last completed nominal week, and the per-week ratings so a
caller can reproduce the engine's slope features (the parity check).
"""
import csv
from pathlib import Path

import numpy as np

HFA = 2.5
FIRST_WEEK = 4


def _truthy(v):
    return str(v).strip().lower() in ("true", "1", "1.0")


def load_games(schedule_csv):
    games = []
    with Path(schedule_csv).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not _truthy(r["completed"]):
                continue
            if r["season_type"] != "regular" or r["away_division"] != "fbs" or r["home_division"] != "fbs":
                continue
            games.append((int(r["week"]), r["a"], r["h"], float(r["away_points"]),
                          float(r["home_points"]), _truthy(r["neutral_site"])))
    if not games:
        raise ValueError("No completed FBS regular-season games")
    return games


def weekly_ratings(games, teams=None):
    """dict week -> {team: rating}, ratings[w] fit on every completed game with week <= w."""
    teams = sorted(teams or {t for g in games for t in g[1:3]})
    ix = {t: i for i, t in enumerate(teams)}
    last = max(g[0] for g in games)
    out = {}
    for w in range(FIRST_WEEK, last + 1):
        rows, y = [], []
        for wk, a, h, ap, hp, neutral in games:
            if wk <= w:
                v = np.zeros(len(teams)); v[ix[a]] = 1; v[ix[h]] = -1
                rows.append(v); y.append(ap - hp + (0 if neutral else HFA))
        rows.append(np.ones(len(teams))); y.append(0)
        out[w] = dict(zip(teams, np.linalg.lstsq(np.array(rows), np.array(y), rcond=None)[0]))
    return out


def latest_ratings(schedule_csv, teams=None):
    """(ratings after the last completed week, that week, completed game count)."""
    games = load_games(schedule_csv)
    r = weekly_ratings(games, teams)
    wk = max(r)
    return r[wk], wk, len(games)
