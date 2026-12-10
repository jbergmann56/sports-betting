"""Provisional NCAAFB chronology: recorded ESPN observations onto the R13 schedule schema.

The R13 feature refresh (`cfb_features.compute`) needs a season schedule in which every week
before the slate is complete. R13's own tools only fill finals for event IDs that are already
in the schedule, and only append future-dated rows. That leaves three gaps that this module
closes without editing the base file or any frozen evidence:

* finals for scheduled games (week 13 onward in the R13 base);
* kickoff corrections where the provider schedule moved a game;
* events missing from the base (flex-scheduled games held as ``LOCAL_REVIEW:`` placeholders,
  conference championships).

Rules:

* The base schedule is read, never written. The output is a new file (``open('x')``).
* A placeholder is resolved only when exactly one observed event has the same season, week,
  away and home team IDs (taken from the base's own team-ID map) and the same kickoff.
* Existing event IDs must keep their team IDs and week. A different final score for a game
  the base already records as final, a tie, or a team/week mismatch stops the build.
* New events are appended only for the base season, ESPN regular season (type 2), and teams
  already in the base's FBS team map. FCS opponents and postseason events (bowls, CFP) are
  listed as skipped, never added.
* Finals are applied only for games that started at or before ``through``.
* Each observation keeps its evidence class: ``ESPN_RAW_CAPTURE`` (bytes recorded by
  ``python -m gambling results fetch``) or ``BROWSER_OBSERVATION_TEXT`` (text read through
  a browser, with the SHA-256 of that text). The output is labelled
  PROVISIONAL_SOURCE_DECLARED_NOT_AUTHENTICATED either way. It is a feature input, not a
  certified chronology, and it changes no model, tier or authorization.

``python -m gambling ncaafb chronology --base BASE.csv --through 2026-12-11T00:00:00Z
--output OUT.csv`` reads the raw NCAAFB captures from the local database.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional

STATUS = "PROVISIONAL_SOURCE_DECLARED_NOT_AUTHENTICATED"
RAW = "ESPN_RAW_CAPTURE"
BROWSER = "BROWSER_OBSERVATION_TEXT"
LOCAL = "LOCAL_REVIEW:"
NEEDED = ("game_id", "season", "week", "season_type", "start_date", "completed", "neutral_site",
          "away_id", "away_team", "away_division", "away_points",
          "home_id", "home_team", "home_division", "home_points", "a", "h")


class ChronologyError(ValueError):
    pass


@dataclass(frozen=True)
class Event:
    event_id: str
    season: int
    season_type: int
    week: int
    start_utc: str          # ISO 8601, UTC, seconds precision
    completed: bool
    neutral: bool
    away_id: int
    home_id: int
    away_score: Optional[int]
    home_score: Optional[int]
    note: str
    evidence: str
    evidence_ref: str


def utc(value: str) -> datetime:
    d = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if d.tzinfo is None:
        raise ChronologyError(f"timestamp without zone: {value}")
    return d.astimezone(timezone.utc)


def _iso(value: str) -> str:
    return utc(value).strftime("%Y-%m-%dT%H:%M:%SZ")


def _base_time(value: str) -> str:
    """The base file's own format, e.g. 2026-12-12T20:00:00.000Z."""
    return utc(value).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def _score(v) -> Optional[int]:
    if v in (None, ""):
        return None
    if isinstance(v, dict):
        v = v.get("value", v.get("displayValue"))
    return int(float(v))


# ------------------------------------------------------------------ observation sources
def events_from_scoreboard(body: bytes, ref: str) -> list[Event]:
    """Parse one raw ESPN college-football scoreboard response."""
    data = json.loads(body)
    out = []
    for e in data.get("events", []):
        comp = e["competitions"][0]
        teams = {c["homeAway"]: c for c in comp["competitors"]}
        if set(teams) != {"home", "away"}:
            raise ChronologyError(f"event {e.get('id')}: expected one home and one away competitor")
        status = (comp.get("status") or e.get("status"))["type"]
        done = bool(status.get("completed")) and status.get("state") == "post"
        a, h = teams["away"], teams["home"]
        out.append(Event(
            str(e["id"]), int(e["season"]["year"]), int(e["season"]["type"]), int(e["week"]["number"]),
            _iso(e["date"]), done, bool(comp.get("neutralSite")), int(a["team"]["id"]), int(h["team"]["id"]),
            _score(a.get("score")) if done else None, _score(h.get("score")) if done else None,
            "/".join(n.get("headline", "") for n in comp.get("notes") or []), RAW, ref))
    return out


def events_from_db(con: sqlite3.Connection, *, since: str = "", through: str = "9999-12-31") -> list[Event]:
    """Every recorded NCAAFB scoreboard body, oldest retrieval first."""
    rows = con.execute(
        "SELECT capture_id, body_sha256, requested_date, retrieved_utc, body FROM espn_result_captures "
        "WHERE sport = 'NCAAFB' AND requested_date >= ? AND requested_date <= ? ORDER BY retrieved_utc",
        (since, through)).fetchall()
    out = []
    for capture_id, sha, day, retrieved, body in rows:
        out += events_from_scoreboard(body, f"capture:{capture_id[:16]} body_sha256:{sha} date:{day} retrieved:{retrieved}")
    return out


def events_from_tsv(path: Path) -> list[Event]:
    """Browser-observed text with the SHA-256 of each scoreboard text it came from."""
    out = []
    with Path(path).open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            done = r["completed"] == "true"
            out.append(Event(
                r["event_id"], int(r["season"]), int(r["season_type"]), int(r["week"]), _iso(r["start_utc"]), done,
                r["neutral"] == "true", int(r["away_id"]), int(r["home_id"]),
                _score(r["away_score"]) if done else None, _score(r["home_score"]) if done else None, r["note"],
                BROWSER, f"date:{r['capture_date']} text_sha256:{r['capture_text_sha256']}"))
    return out


def merge(events: Iterable[Event]) -> dict[str, Event]:
    """Latest observation per event; two different finals for one event stop the build."""
    out: dict[str, Event] = {}
    for e in events:
        prior = out.get(e.event_id)
        if prior and prior.completed and e.completed and \
                (prior.away_score, prior.home_score) != (e.away_score, e.home_score):
            raise ChronologyError(f"conflicting provider finals for {e.event_id}")
        if prior and prior.completed and not e.completed:
            continue  # a later non-final view never replaces a recorded final
        out[e.event_id] = e
    return out


# ------------------------------------------------------------------ build
def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _team_map(rows: list[dict]) -> tuple[dict[int, dict], dict[str, int]]:
    by_id: dict[int, dict] = {}
    for r in rows:
        if r["game_id"].startswith(LOCAL):
            continue
        for side, key in (("away", "a"), ("home", "h")):
            tid = int(float(r[side + "_id"]))
            info = {"team": r[side + "_team"], "key": r[key], "division": r[side + "_division"],
                    "conference": r.get(side + "_conference", "")}
            if by_id.setdefault(tid, info)["key"] != info["key"]:
                raise ChronologyError(f"team ID {tid} has two names in the base")
    by_key = {}
    for tid, info in by_id.items():
        if info["key"] in by_key:
            raise ChronologyError(f"team key {info['key']} has two IDs in the base")
        by_key[info["key"]] = tid
    return by_id, by_key


def build(base: Path, events: Iterable[Event], *, through: str, output: Path) -> dict:
    base, output = Path(base), Path(output)
    with base.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        header = list(reader.fieldnames or [])
        rows = [dict(r) for r in reader]
    missing = [c for c in NEEDED if c not in header]
    if missing:
        raise ChronologyError(f"base schedule lacks {missing}")
    seasons = {r["season"] for r in rows}
    if len(seasons) != 1:
        raise ChronologyError("base schedule must hold one season")
    season = int(next(iter(seasons)))
    ids = [r["game_id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ChronologyError("duplicate base game_id")
    cut = utc(through)
    by_id, by_key = _team_map(rows)
    obs = merge(events)
    used: set[str] = set()
    log = {"finals_applied": [], "kickoffs_corrected": [], "placeholders_resolved": [], "placeholders_unresolved": [],
           "appended": [], "skipped": [], "conflicts": []}
    id_fmt = lambda v: f"{int(v)}.0"       # the base file's own float formatting
    pts_fmt = lambda v: f"{int(v)}.0"

    for r in rows:
        if r["game_id"].startswith(LOCAL):
            aid, hid = by_key.get(r["a"]), by_key.get(r["h"])
            cands = [e for e in obs.values() if e.event_id not in ids and e.season == season and
                     e.week == int(r["week"]) and (e.away_id, e.home_id) == (aid, hid) and
                     utc(e.start_utc) == utc(r["start_date"])] if aid and hid else []
            if len(cands) != 1:
                log["placeholders_unresolved"].append({"game_id": r["game_id"], "candidates": len(cands)})
                continue
            e = cands[0]
            log["placeholders_resolved"].append({"placeholder": r["game_id"], "event_id": e.event_id,
                                                 "evidence": e.evidence})
            r["game_id"], r["away_id"], r["home_id"] = e.event_id, id_fmt(aid), id_fmt(hid)
        e = obs.get(r["game_id"])
        if e is None:
            continue
        used.add(e.event_id)
        if (int(float(r["away_id"])), int(float(r["home_id"]))) != (e.away_id, e.home_id) or int(r["week"]) != e.week:
            log["conflicts"].append({"event_id": e.event_id, "reason": "team IDs or week differ from base"})
            continue
        if utc(r["start_date"]) != utc(e.start_utc):
            log["kickoffs_corrected"].append({"event_id": e.event_id, "base": r["start_date"], "provider": e.start_utc,
                                              "evidence": e.evidence})
            r["start_date"] = _base_time(e.start_utc)
        if not e.completed or utc(e.start_utc) > cut:
            continue
        if e.away_score == e.home_score:
            log["conflicts"].append({"event_id": e.event_id, "reason": "tied final"})
            continue
        if r["completed"] == "True":
            if (int(float(r["away_points"])), int(float(r["home_points"]))) != (e.away_score, e.home_score):
                log["conflicts"].append({"event_id": e.event_id, "reason": "provider final differs from base final"})
            continue
        r["away_points"], r["home_points"], r["completed"] = pts_fmt(e.away_score), pts_fmt(e.home_score), "True"
        log["finals_applied"].append({"event_id": e.event_id, "away": e.away_score, "home": e.home_score,
                                      "evidence": e.evidence})

    known = {r["game_id"] for r in rows}
    matchups = {(r["week"], r["a"], r["h"]) for r in rows}   # R13 append_schedule identity rule
    for e in sorted(obs.values(), key=lambda x: (x.week, x.start_utc, x.event_id)):
        if e.event_id in known or e.event_id in used:
            continue
        reason = None
        if e.season != season:
            reason = "OTHER_SEASON"
        elif e.season_type != 2:
            reason = "POSTSEASON_NOT_IN_REGULAR_CHRONOLOGY"
        elif e.away_id not in by_id or e.home_id not in by_id:
            reason = "TEAM_NOT_IN_FBS_BASE"
        elif (str(e.week), by_id[e.away_id]["key"], by_id[e.home_id]["key"]) in matchups:
            reason = "POSSIBLE_DUPLICATE_UNRESOLVED_IDENTITY"
        if reason:
            log["skipped"].append({"event_id": e.event_id, "reason": reason})
            continue
        final = e.completed and utc(e.start_utc) <= cut
        if final and e.away_score == e.home_score:
            log["conflicts"].append({"event_id": e.event_id, "reason": "tied final"})
            continue
        a, h = by_id[e.away_id], by_id[e.home_id]
        new = {c: "" for c in header}
        new.update(game_id=e.event_id, season=str(season), week=str(e.week), season_type="regular",
                   start_date=_base_time(e.start_utc), completed="True" if final else "False",
                   neutral_site="True" if e.neutral else "False",
                   away_id=id_fmt(e.away_id), away_team=a["team"], away_division=a["division"],
                   home_id=id_fmt(e.home_id), home_team=h["team"], home_division=h["division"],
                   away_points=pts_fmt(e.away_score) if final else "", home_points=pts_fmt(e.home_score) if final else "",
                   a=a["key"], h=h["key"])
        for col, val in (("season_type_id", "2.0"), ("away_conference", a["conference"]),
                         ("home_conference", h["conference"]), ("notes", e.note)):
            if col in new:
                new[col] = val
        rows.append(new)
        known.add(e.event_id)
        matchups.add((new["week"], new["a"], new["h"]))
        log["appended"].append({"event_id": e.event_id, "week": e.week, "matchup": f"{a['team']} @ {h['team']}",
                                "final": final, "neutral": e.neutral, "note": e.note, "evidence": e.evidence})

    if log["conflicts"]:
        raise ChronologyError("conflicts; nothing written: " + json.dumps(log["conflicts"]))
    with output.open("x", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    evidence = sorted({(e.evidence, e.evidence_ref) for e in obs.values()})
    return {"status": STATUS, "production": "NO", "model_authority_changed": False,
            "base": str(base), "base_sha256": _sha(base), "base_rows": len(ids), "season": season,
            "through_utc": cut.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "observed_events": len(obs), "evidence_classes": sorted({e for e, _ in evidence}),
            "evidence_refs": [r for _, r in evidence],
            "output": str(output), "output_sha256": _sha(output), "output_rows": len(rows),
            "counts": {k: len(v) for k, v in log.items()}, **log,
            "scope": "Provider-declared schedule and finals assembled after the fact. Feature input only; "
                     "not an authenticated pregame chronology."}


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m gambling ncaafb chronology", description=__doc__.split("\n\n")[0])
    p.add_argument("--base", required=True, type=Path, help="R13-schema season schedule (read only)")
    p.add_argument("--through", required=True, help="apply finals for games started at or before this UTC time")
    p.add_argument("--output", required=True, type=Path, help="new schedule CSV (must not exist)")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--observations", type=Path, help="browser-observation TSV instead of the local database")
    src.add_argument("--db", type=Path, help="gambling.sqlite (default: the configured data directory)")
    p.add_argument("--since", default="", help="first ESPN requested_date to read from the database")
    a = p.parse_args(argv)
    if a.observations:
        events = events_from_tsv(a.observations)
    else:
        if a.db is None:
            from ...config import default_paths
            from ... import db as dbmod
            con = dbmod.open_database(default_paths())
        else:
            con = sqlite3.connect(a.db)
        try:
            events = events_from_db(con, since=a.since)
        finally:
            con.close()
    receipt = build(a.base, events, through=a.through, output=a.output)
    receipt_path = a.output.with_suffix(a.output.suffix + ".receipt.json")
    with receipt_path.open("x", encoding="utf-8") as f:
        json.dump(receipt, f, indent=2)
    print(json.dumps({k: receipt[k] for k in ("status", "output", "output_sha256", "output_rows", "counts")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
