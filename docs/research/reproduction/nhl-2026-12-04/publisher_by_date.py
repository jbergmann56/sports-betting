"""Pregame home probability disagreement by date. No outcomes or fitting."""
import csv
from collections import Counter, defaultdict
from datetime import datetime as dt
from decimal import Decimal as D

import momentum_editions as momentum
import puckcast_editions as puck
from momentum_editions import HERE, checked, index, render

PLAN = "0ffaff3a936f767a95a9e85cdf9ce7e3ec4fc6aba63658989152e7bf21e4efcc"
PINS = {
    "momentum_editions.csv": "dec4fb0730c526f3fd36e38a50aa5e89467316ff52e0f8cee13d5233aaefa618",
    "momentum_sources.csv": "56a32a268435309cbf131169e985df5fabee7c2693448721e8531b9ecfe7742e",
    "puckcast_edition_audit.csv": "48b5b6a638e2e6b7f2cf7ed11a24036c04fd44e66b2f8df53e05eb7f5904503d",
    "puckcast_edition_sources.csv": "36525c13968cf35e60d413ae0978ccce54b9a18547e6dc658cef8b4f763a47c8",
    "puckcast_dec29_gameday_ml.csv": "e8e0e50c8e5c5e184b9bee40c7eb58a3e283255a7ca744fe4e8a82ee902b172c",
}


def match(first, second):
    left = index([g for g in first if g["role"] == "PREGAME"], lambda g: g["game_id"])
    right = index([g for g in second if g["edition"] == "GAME_DAY"], lambda g: g["game_id"])
    if left.keys() != right.keys():
        raise ValueError("Unmatched games")
    games = []
    for key in sorted(left):
        m, p = left[key], right[key]
        if not key or any(m[k] != p[k] for k in ("day", "away", "home")):
            raise ValueError("Event mismatch")
        start = dt.fromisoformat(p["start_utc"])
        if start != dt.fromisoformat(m["start_utc"]) or any(
                dt.fromisoformat(r["received"]) >= start for r in (m, p)):
            raise ValueError("Start or receipt mismatch")
        if D(p["momentum_home"]) != D(m["display_home"]):
            raise ValueError("Changed display")
        base = D(p["p_home"])
        if not all(0 < v < 1 for v in (base, D(m["display_home"]), D(m["pure_home"]))):
            raise ValueError("Invalid probability")
        games.append(dict(day=m["day"], game_id=key, market=int(m["market_home_status"] != "NO_FIELDS"),
                          display=100*(D(m["display_home"])-base), pure=100*(D(m["pure_home"])-base)))
    return games


def moments(values):
    if not values:
        raise ValueError("No games")
    avg = sum(values)/D(len(values))
    within = sum((v-avg)**2 for v in values)/len(values)
    return dict(mean_pp=avg, mean_square=sum(v*v for v in values)/D(len(values)),
                daily_square=avg*avg, within=within)


def reconcile(row):
    assert abs(row["daily_square"]+row["within"]-row["mean_square"]) < D("1e-20")
    row["within_share"] = row["within"]/row["mean_square"] if row["mean_square"] else ""
    return row


def combine(days, mode, omit=""):
    if mode not in ("date", "game") or (omit and not any(d["day"] == omit for d in days)):
        raise ValueError("Unknown mode or day")
    kept = [d for d in days if d["day"] != omit]
    if not kept:
        raise ValueError("No dates")
    source, = {d["source"] for d in kept}
    row = dict(source=source, weight=mode, omitted=omit, dates=len(kept),
               games=sum(d["games"] for d in kept), market=sum(d["market"] for d in kept))
    weights = [1 if mode == "date" else d["games"] for d in kept]
    for key in ("mean_pp", "mean_square", "daily_square", "within"):
        row[key] = sum(d[key]*w for d, w in zip(kept, weights))/sum(weights)
    return reconcile(row)


def summarize(games, source):
    by_date = defaultdict(list)
    for g in games:
        by_date[g["day"]].append(g)
    return [reconcile(dict(source=source, day=day, games=len(group), market=sum(g["market"] for g in group),
                           **moments([g[source] for g in group]))) for day, group in sorted(by_date.items())]


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    checked((HERE/"../../decisions/2027-01-01-nhl-kelly-ml-difference.md").read_text(encoding="utf8").encode(), PLAN)
    replay = {**momentum.audit(root), **puck.audit(root)}
    assert replay.keys() == PINS.keys()
    for name, digest in PINS.items():
        assert checked((HERE/name).read_text(encoding="utf8").encode(), digest) == replay[name].encode()
    m, p = [list(csv.DictReader(replay[f].splitlines())) for f in ("momentum_editions.csv", "puckcast_edition_audit.csv")]
    games = match(m, p)
    assert Counter(g["day"] for g in games) == {"2026-12-"+d: n for d, n in (
        ("19", 9), ("20", 9), ("21", 5), ("28", 7), ("29", 11))}
    assert all(g["market"] == (g["day"] == "2026-12-28") for g in games)
    daily, total, cuts = [], [], []
    for source in ("display", "pure"):
        rows = summarize(games, source)
        daily.extend(rows)
        for mode in ("game", "date"):
            total.append(combine(rows, mode))
            cuts.extend(combine(rows, mode, d["day"]) for d in rows)
    return {"publisher_by_date": render(total), "publisher_by_date_days": render(daily),
            "publisher_by_date_cuts": render(cuts)}
