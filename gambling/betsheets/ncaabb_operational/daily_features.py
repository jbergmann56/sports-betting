"""Derive same-date NCAABB feature reference rows from verified ESPN receipts.

Research only. ``build`` returns one uniform reference dict per pasted quote for
``replay_board.merge`` and then ``receipts.bind`` (which fills T-Rank; merge fills
prices). Nothing here fetches data, scores games or changes week/model authority.

Modes:
* ``official`` - no original WEEK code or quote authority exists, so every row is
  blocked and no week or pregame rating is derived.
* ``archive`` / ``inferred`` - week is inferred from the calendar (week 1 begins
  2026-11-01, the season's first scheduled game; week 8 begins 2026-12-20). Weeks 1-7 use the frozen Early prior with masked slopes. From week 8
  ``archive`` is blocked; ``inferred`` solves the original V1 ridge graph (prior
  weight 5) on strictly earlier D1 regular-season finals.
"""

import csv
import hashlib
import json
import math
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

if __package__:
    from .intake import CHICAGO, check_sources, parse_time
    from .receipts import key
else:
    from intake import CHICAGO, check_sources, parse_time
    from receipts import key

    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # repo root, script mode
from gambling.features.ncaabb_calendar import (  # noqa: E402 (pure; no pandas/numpy)
    SEASON_2027_START,
    season_week as _calendar_week,
)

SEASON = 2027
SEASON_START = SEASON_2027_START  # first scheduled game; shared week-1 anchor
ESTABLISHED_WEEK = 8
PRIOR_WEIGHT = 5.0
LAG_DAYS = 29
EARLY_ASOF = "2026-10-31"
EARLY_MAX_RESULT = "2026-04-07"
MODES = ("official", "inferred", "archive")
SIDES = ("away", "home")
RATINGS = ("srs", "osrs", "def_allowance")
PRIOR_COLUMNS = ("team_id",) + RATINGS + ("league_baseline_per_team",)
WEEK_SOURCE = "Calendar inference: week 1 begins 2026-11-01; no original WEEK code"
NO_WEEK_SOURCE = "No original WEEK code; week not derived"
# A full ESPN scoreboard page may silently omit games; refuse it as truncated.
ESPN_PAGE_LIMIT = 1000


def season_week(day):
    """Inferred season week: 1 + whole weeks since 2026-11-01; earlier dates refused."""
    if day < SEASON_START:
        raise ValueError(f"{day} precedes the {SEASON} season history start")
    return _calendar_week(day, SEASON_START)


def _finite(value, what):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{what}: numeric value required") from None
    if not math.isfinite(number):
        raise ValueError(f"{what}: finite value required")
    return number


def read_prior(path):
    """Return ``({team_id: (srs, osrs, def_allowance)}, baseline)`` from the frozen prior."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not set(PRIOR_COLUMNS) <= set(reader.fieldnames or ()):
            raise ValueError(f"Prior ratings need columns {list(PRIOR_COLUMNS)}")
        rows = list(reader)
    prior, baselines = {}, set()
    for i, row in enumerate(rows):
        tid = (row["team_id"] or "").strip()
        if not tid.isdigit() or tid in prior:
            raise ValueError(f"Prior row {i + 1}: missing or duplicate team_id")
        prior[tid] = tuple(_finite(row[c], f"prior {tid} {c}") for c in RATINGS)
        baseline = row["league_baseline_per_team"]
        baselines.add(_finite(baseline, f"prior {tid} baseline"))
    if len(baselines) != 1:
        raise ValueError("Prior ratings need one league_baseline_per_team")
    return prior, baselines.pop()


def _load(source, day, archive, now):
    """Verify the manifest and hashes; return ``{file: (captured, events or None)}``."""
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8-sig"))
    check_sources(manifest, now=now, day=day, archive=archive)
    files = {}
    for receipt in manifest:
        name = receipt["file"]
        raw = (source / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != receipt["sha256"]:
            raise ValueError("Changed receipt " + name)
        events = None
        if name != "trank.json":
            events = json.loads(raw).get("events")
            if not isinstance(events, list):
                raise ValueError(name + ": events list required")
            if len(events) >= ESPN_PAGE_LIMIT:
                raise ValueError(f"{name}: {len(events)} events; truncated ESPN page")
        files[name] = (parse_time(receipt["captured"], name + " captured"), events)
    return files


def _event(e, what):
    """Normalize one ESPN event, validating its identity and both participants."""
    try:
        eid = e["id"]
        competitions = e["competitions"]
        if not isinstance(eid, str) or not eid.isdigit() or len(competitions) != 1:
            raise ValueError
        comp = competitions[0]
        sides = {c["homeAway"]: c for c in comp["competitors"]}
        if len(comp["competitors"]) != 2 or set(sides) != set(SIDES):
            raise ValueError
        teams = {s: sides[s]["team"] for s in SIDES}
        ids = tuple(str(teams[s]["id"]).strip() for s in SIDES)
        if not all(i.isdigit() for i in ids) or ids[0] == ids[1]:
            raise ValueError
        season = e["season"]
        status = e["status"]["type"]
        return dict(
            id=eid,
            tip=parse_time(e["date"], f"{what} {eid} date"),
            season=(season["year"], season["type"]),
            completed=status["completed"] is True,
            status=status["name"],
            neutral=comp.get("neutralSite"),
            ids=ids,
            locations=tuple(key(teams[s]["location"]) for s in SIDES),
            d1=tuple(
                str(teams[s].get("conferenceId", "")).strip().isdigit() for s in SIDES
            ),
            scores=tuple(sides[s].get("score") for s in SIDES),
        )
    except (KeyError, TypeError, AttributeError, ValueError):
        raise ValueError(f"{what}: invalid event identity or participants") from None


def _history(files, day):
    """Strictly earlier D1 regular-season finals, refusing partial or leaky history."""
    names = [
        (SEASON_START + timedelta(days=n)).strftime("%Y%m%d.json")
        for n in range((day - SEASON_START).days)
    ]
    missing = [name for name in names if name not in files]
    if missing:
        raise ValueError(f"Partial history; missing daily receipts: {missing}")
    finals, seen = [], set()
    for name in names:
        captured, events = files[name]
        ids = set()
        for raw in events:
            e = _event(raw, name)
            if e["id"] in ids:
                raise ValueError(f"{name}: duplicate ESPN event {e['id']}")
            ids.add(e["id"])
            if not e["completed"]:
                continue
            if e["id"] in seen:
                raise ValueError(f"Duplicate final ESPN event {e['id']}")
            seen.add(e["id"])
            if e["status"] != "STATUS_FINAL":
                raise ValueError(f"{e['id']}: unexpected final status {e['status']}")
            if e["season"][0] != SEASON:
                raise ValueError(f"{e['id']}: final outside the {SEASON} season")
            played = e["tip"].astimezone(CHICAGO).date()
            if played >= day:
                raise ValueError(f"{e['id']}: same-day or future result in history")
            if e["tip"] >= captured:
                raise ValueError(f"{e['id']}: final precedes its receipt capture")
            if e["season"][1] != 2 or not all(e["d1"]):
                continue
            if not all(isinstance(s, str) and s.isdigit() for s in e["scores"]):
                raise ValueError(f"{e['id']}: final scores missing")
            finals.append((played, *e["ids"], *map(int, e["scores"])))
    return finals


def _slate(files, day):
    """Index same-CT-date ESPN events by ``receipts.key`` location pair."""
    name = day.strftime("%Y%m%d.json")
    slate, ids = {}, set()
    for raw in files[name][1]:
        e = _event(raw, name)
        if e["id"] in ids:
            raise ValueError(f"{name}: duplicate ESPN event {e['id']}")
        ids.add(e["id"])
        if e["tip"].astimezone(CHICAGO).date() != day:
            continue
        if e["season"] != (SEASON, 2):
            raise ValueError(f"{e['id']}: not a {SEASON} regular-season event")
        if not isinstance(e["neutral"], bool):
            raise ValueError(f"{e['id']}: neutral site flag missing")
        if e["locations"][0] == e["locations"][1]:
            raise ValueError(f"{e['id']}: ambiguous team locations")
        slate.setdefault(e["locations"], []).append(e)
    return slate


def _conflicts(slate):
    """Team IDs with more than one same-date game or location, or sharing a location."""
    games, owners = {}, {}
    for events in slate.values():
        for e in events:
            for team, location in zip(e["ids"], e["locations"]):
                games.setdefault(team, []).append(location)
                owners.setdefault(location, set()).add(team)
    bad = {team for team, locations in games.items() if len(locations) > 1}
    return bad | {team for teams in owners.values() if len(teams) > 1 for team in teams}


def _match(slate, away, home):
    pair = key(away), key(home)
    hits = [(e, False) for e in slate.get(pair, [])]
    hits += [(e, True) for e in slate.get(pair[::-1], [])]
    if not hits:
        raise ValueError(f"No same-date ESPN event for {away} at {home}")
    if len(hits) > 1:
        raise ValueError(f"Ambiguous ESPN event for {away} at {home}")
    e, reverse = hits[0]
    if reverse and not e["neutral"]:
        raise ValueError(f"Team orientation reverses non-neutral event {e['id']}")
    return e, e["ids"][::-1] if reverse else e["ids"]


def solve_season(games, prior, baseline, weight=PRIOR_WEIGHT):
    """Original V1 ridge graph from the Nov 1 ``prepare_and_score.solve_season``.

    ``games`` are ``(date, away_id, home_id, away_score, home_score)``. Teams without a
    prior shrink toward zero. Returns ``{team_id: (srs, osrs, def_allowance)}``.
    """
    import numpy as np

    ids = sorted({g[1] for g in games} | {g[2] for g in games})
    if not ids:
        return {}
    ix = {t: i for i, t in enumerate(ids)}
    n = len(ids)
    a = np.zeros((n, n))
    count, mov, scored, allowed = (np.zeros(n) for _ in range(4))
    for _, away, home, away_score, home_score in games:
        i, j = ix[away], ix[home]
        a[i, j] += 1
        a[j, i] += 1
        count[i] += 1
        count[j] += 1
        mov[i] += away_score - home_score
        mov[j] += home_score - away_score
        scored[i] += away_score
        scored[j] += home_score
        allowed[i] += home_score
        allowed[j] += away_score
    pr, po, pa = (
        np.array([prior.get(t, (0.0, 0.0, 0.0))[k] for t in ids]) for k in range(3)
    )
    deg = np.diag(count + weight)
    try:
        from scipy.sparse import csc_matrix
        from scipy.sparse.linalg import spsolve
    except ImportError:
        solve = np.linalg.solve
    else:

        def solve(m, b):
            return spsolve(csc_matrix(m), b)

    srs = solve(deg - a, mov + weight * pr)
    comp = solve(
        np.block([[deg, a], [a, deg]]),
        np.r_[
            scored - baseline * count + weight * po,
            allowed - baseline * count + weight * pa,
        ],
    )
    return {
        t: (float(srs[i]), float(comp[i]), float(comp[n + i])) for t, i in ix.items()
    }


def build(day, quotes, sources, prior_path, mode, *, now=None):
    """Return one reference row per pasted quote, in paste order.

    A game is blocked, without affecting other games, unless both teams carry an
    ESPN conferenceId and a non-conflicting same-date identity, whatever the prior.
    """
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    if not isinstance(day, date) or isinstance(day, datetime):
        raise ValueError("day must be a datetime.date")
    if day < SEASON_START or day.year + (day.month >= 7) != SEASON:
        raise ValueError(f"Only the {SEASON} season from {SEASON_START} is supported")
    now = now or datetime.now(timezone.utc)
    prior, baseline = read_prior(prior_path)
    files = _load(Path(sources), day, mode == "archive", now)
    slate = _slate(files, day)
    conflicts = _conflicts(slate)
    official = mode == "official"
    week = "" if official else season_week(day)
    finals = [] if official else _history(files, day)
    counts = {}
    for game in finals:
        for team in game[1:3]:
            counts[team] = counts.get(team, 0) + 1
    established = not official and week >= ESTABLISHED_WEEK
    current = lag = {}
    if established and mode == "inferred":
        current = solve_season(finals, prior, baseline)
        cutoff = day - timedelta(days=LAG_DAYS)
        lag = solve_season([g for g in finals if g[0] <= cutoff], prior, baseline)
    rows, used = [], set()
    for quote in quotes:
        e, ids = _match(slate, quote["away_team"], quote["home_team"])
        if e["id"] in used:
            raise ValueError(f"Duplicate quote for ESPN event {e['id']}")
        used.add(e["id"])
        d1 = dict(zip(e["ids"], e["d1"]))
        row = dict(
            game_id="ESPN_" + e["id"],
            espn_game_id=e["id"],
            season=SEASON,
            game_date=day.isoformat(),
            start_time_utc=e["tip"].astimezone(timezone.utc).isoformat(),
            tip=e["tip"].astimezone(CHICAGO).strftime("%I:%M %p").lstrip("0"),
            neutral_site=e["neutral"],
            away_team=quote["away_team"],
            home_team=quote["home_team"],
            block_reason="",
            season_week=week,
            model_week_source=NO_WEEK_SOURCE if official else WEEK_SOURCE,
            rating_asof_date="",
            rating_max_result_date="",
            pregame_no_future_results=not official,
            d1_vs_d1=all(d1[t] and t in prior for t in ids),
            prior_scoring_baseline_per_team=baseline,
        )
        reasons = []
        unsupported = official or (established and mode == "archive")
        if official:
            reasons.append("Official WEEK code and quote authority unavailable")
        elif unsupported:
            reasons.append("Archive replay features unsupported from week 8")
        elif not established:
            row.update(
                rating_asof_date=EARLY_ASOF, rating_max_result_date=EARLY_MAX_RESULT
            )
        elif finals:
            row.update(
                rating_asof_date=day.isoformat(),
                rating_max_result_date=max(g[0] for g in finals).isoformat(),
            )
        for side, team in zip(SIDES, ids):
            p = prior.get(team)
            row[side + "_id"] = team
            row[side + "_games_before"] = "" if official else counts.get(team, 0)
            for i, name in enumerate(RATINGS):
                row[f"{side}_prior_{name}"] = "" if p is None else p[i]
                row[f"{side}_{name}_pregame"] = ""
            row[side + "_srs_slope_28d"] = ""
            # Current-game identity gates apply regardless of frozen prior presence.
            if not d1[team]:
                reasons.append(f"D1 conference not established ({side})")
            if team in conflicts:
                reasons.append(f"Conflicting same-date ESPN team identity ({side})")
            if p is None:
                reasons.append(f"Missing frozen prior rating ({side})")
            elif unsupported or not d1[team] or team in conflicts:
                continue
            elif not established:
                for i, name in enumerate(RATINGS):
                    row[f"{side}_{name}_pregame"] = p[i]
            elif team in current and team in lag:
                for i, name in enumerate(RATINGS):
                    row[f"{side}_{name}_pregame"] = current[team][i]
                row[side + "_srs_slope_28d"] = current[team][0] - lag[team][0]
            else:
                reasons.append(f"No pregame finals for 28-day slope ({side})")
        row["block_reason"] = "; ".join(reasons)
        rows.append(row)
    return rows
