"""Offline NBA scoring runtime: frozen R4 champion + R3 challenger + V3 full market -> full-market workbook.

Runs inside the exported ``NBA_SCORING_RUNTIME`` package (``gambling.pipeline.nba_export``) and in the repo. It
adds no model code: scoring is ``fullmarket.run_frozen`` (pinned, hash-verified frozen ``nba.py score``), the
probability layer is the frozen V3 module, rows and workbook are ``nba_fullmarket.build_rows`` /
``write_workbook``, and authority comes from the release registry built from the bundled migrations.

Quotes are supplied by hand (automated line retrieval is out of scope):

* ``.json``: the frozen scorer's quote JSON, one entry per game, either the native 12-field list
  ``[date, "Away @ Home", away, home, away_spread, away_spread_odds, home_spread_odds, away_ml, home_ml, total,
  over_odds, under_odds]`` or an object with those names (``date, away, home, away_spread, ...``) plus optional
  ``start_utc`` and ``event_id``. ``--as-of`` (when the lines were read) is required: it fixes which registry
  status applies and is recorded as user-asserted.
* ``.csv``: a capture ``quotes.csv`` (``python -m gambling capture`` format, with price ids and timestamps),
  with ``--date``.

Nothing is written to any database, nothing is wagered, nothing is promoted.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
import tempfile
from datetime import date as Date, datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from gambling.models.nba import fullmarket as fm
from gambling.pipeline import nba_fullmarket as fmp

MANIFEST_NAME = "PACKAGE_MANIFEST.json"
DEPRECATION = ("DEPRECATED (NBA migration N6, 2026-12-08): the operational NBA command is "
               "`python -m gambling daily NBA --date D --board FILE --as-of UTC` (or --capture). This command still "
               "works for one release as a compatibility alias over the same frozen scorers and row builder; it writes no "
               "run record and no betsheet_run_v1 files.")
RUNTIME_ID = "gambling.pipeline.nba_runtime/2"
FIELDS = ["date", "game", "away", "home", "away_spread", "away_spread_odds", "home_spread_odds", "away_ml",
          "home_ml", "total", "over_odds", "under_odds"]
CAPTURE_FIELDS = ["sport", "event_id", "description", "start_utc", "market", "side", "selection", "line",
                  "odds_american", "quote_status", "price_id", "snapshot_as_of_utc", "source_attempt_id",
                  "source_variant"]


class RuntimeInputError(ValueError):
    pass


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _odds(x, what: str) -> float:
    try:
        v = float(x)
    except (TypeError, ValueError):
        raise RuntimeInputError(f"{what}: not a number ({x!r})") from None
    if not math.isfinite(v) or abs(v) < 100:
        raise RuntimeInputError(f"{what}: invalid American odds {x!r} (|odds| must be >= 100)")
    return v


def _line(x, what: str) -> float:
    try:
        v = float(x)
    except (TypeError, ValueError):
        raise RuntimeInputError(f"{what}: missing or non-numeric line ({x!r})") from None
    if not math.isfinite(v) or abs(v * 2 - round(v * 2)) > 1e-9:
        raise RuntimeInputError(f"{what}: line {x!r} is not a whole or half point")
    return v


def _utc(value: str, what: str) -> str:
    try:
        t = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        raise RuntimeInputError(f"{what}: not an ISO timestamp ({value!r})") from None
    if t.utcoffset() is None:
        raise RuntimeInputError(f"{what}: timestamp needs a UTC offset ({value!r})")
    return t.astimezone(timezone.utc).isoformat()


# ------------------------------------------------------------------ quotes
def quotes_from_json(path: Path, as_of_utc: str, allow_incomplete: bool = False) -> tuple[list[list], list[dict], str]:
    """(scorer 12-field rows, capture-like rows for the sheet, slate date) from a manual quotes JSON."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise RuntimeInputError("quotes JSON must be a non-empty list of games")
    as_of = _utc(as_of_utc, "--as-of")
    games, cap, dates, seen = [], [], set(), set()
    for i, g in enumerate(data, 1):
        if isinstance(g, list):
            if len(g) != 12:
                raise RuntimeInputError(f"game {i}: native rows need 12 fields, got {len(g)}")
            g = dict(zip(FIELDS, g))
        elif not isinstance(g, dict):
            raise RuntimeInputError(f"game {i}: expected a list or an object")
        away, home = str(g.get("away") or "").strip(), str(g.get("home") or "").strip()
        if not away or not home or away == home:
            raise RuntimeInputError(f"game {i}: away/home teams missing or identical")
        game = g.get("game") or f"{away} @ {home}"
        if game != f"{away} @ {home}":
            raise RuntimeInputError(f"game {i}: game {game!r} does not match '{away} @ {home}'")
        if game in seen:
            raise RuntimeInputError(f"game {i}: duplicate game {game!r}")
        seen.add(game)
        date = str(g.get("date") or "")
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise RuntimeInputError(f"game {i}: date missing or not YYYY-MM-DD ({date!r})") from None
        dates.add(date)
        def missing(v):
            return allow_incomplete and (v is None or v == "")
        sp = None if missing(g.get("away_spread")) else _line(g.get("away_spread"), f"{game} spread")
        tot = None if missing(g.get("total")) else _line(g.get("total"), f"{game} total")
        if tot is not None and tot <= 0:
            raise RuntimeInputError(f"{game} total: must be positive")
        o = {k: None if missing(g.get(k)) else _odds(g.get(k), f"{game} {k}") for k in
             ("away_spread_odds", "home_spread_odds", "away_ml", "home_ml", "over_odds", "under_odds")}
        start = _utc(g["start_utc"], f"{game} start_utc") if g.get("start_utc") else ""
        if start and start <= as_of:
            raise RuntimeInputError(f"{game}: lines read at/after tip ({as_of} >= {start}); pregame only")
        complete = sp is not None and tot is not None and all(v is not None for v in o.values())
        if complete:
            games.append([date, game, away, home, sp, o["away_spread_odds"], o["home_spread_odds"], o["away_ml"],
                          o["home_ml"], tot, o["over_odds"], o["under_odds"]])
        eid = str(g.get("event_id") or f"MANUAL:{date}:{game}")
        for market, side, sel, line, odds in (
                ("Moneyline", "Away", away, "", o["away_ml"]), ("Moneyline", "Home", home, "", o["home_ml"]),
                ("Spread", "Away", away, sp, o["away_spread_odds"]), ("Spread", "Home", home, -sp if sp is not None else None, o["home_spread_odds"]),
                ("Total", "Over", "Over", tot, o["over_odds"]), ("Total", "Under", "Under", tot, o["under_odds"])):
            cap.append(dict(sport="NBA", event_id=eid, description=game, start_utc=start, market=market, side=side,
                            selection=sel, line=line, odds_american=odds,
                            quote_status=("MISSING_QUOTE" if odds is None or line is None else
                                          "BLOCKED_INCOMPLETE_GAME" if not complete else "USER_SUPPLIED_UNVERIFIED"),
                            price_id="", snapshot_as_of_utc=as_of, source_attempt_id="MANUAL",
                            source_variant="manual_quotes_json"))
    if len(dates) != 1:
        raise RuntimeInputError(f"one slate date per file, got {sorted(dates)}")
    return games, cap, dates.pop()


def quotes_from_capture(path: Path, date: str) -> tuple[list[list], list[dict], str]:
    from gambling.models.nba import r4_legacy as r4
    games = json.loads(r4.quotes_json_from_capture(path, date))
    if not games:
        raise RuntimeInputError(f"capture has no complete pregame NBA board for {date}")
    with open(path, newline="", encoding="utf-8") as f:
        cap = [r for r in csv.DictReader(f) if r["sport"] == "NBA"]
    for r in cap:
        if r["description"] in {g[1] for g in games}:
            _odds(r["odds_american"], f"{r['description']} {r['market']} {r['side']}")
    return games, cap, date


def normalize_team_identity(games: list[list], cap: list[dict], known: set[str]) -> list[dict]:
    """Normalize only the documented Clippers alias against a single history identity.

    Original supplied inputs are archived separately; provider event IDs are never changed.
    Reject ambiguous Clippers matchups in split history; other games retain the frozen history.
    """
    aliases = {"LA Clippers", "Los Angeles Clippers"}
    present = aliases & known
    split_identity = len(present) > 1
    canonical = next(iter(present)) if len(present) == 1 else None
    def team(t):
        if split_identity and t in aliases:
            raise RuntimeInputError("split Clippers identity in history; reconcile derived history before scoring Clippers games")
        if canonical and t in aliases:
            return canonical
        if t not in known:
            raise RuntimeInputError(f"unknown team in supplied board: {t}")
        return t
    mapping, audit, seen = {}, [], set()
    for q in cap:
        original = q["description"]
        if original in mapping:
            continue
        parts = original.split(" @ ")
        if len(parts) != 2:
            raise RuntimeInputError(f"invalid matchup: {original}")
        a, h = map(team, parts)
        normalized = f"{a} @ {h}"
        if a == h or normalized in seen:
            raise RuntimeInputError(f"duplicate or identical matchup after normalization: {normalized}")
        seen.add(normalized)
        mapping[original] = (normalized, a, h)
        if normalized != original:
            audit.append({"original": original, "canonical": normalized})
    for g in games:
        normalized, a, h = mapping[g[1]]
        g[1:4] = [normalized, a, h]
    for q in cap:
        normalized, a, h = mapping[q["description"]]
        original = q["description"]
        q["description"] = normalized
        if q["market"] in ("Spread", "Moneyline"):
            q["selection"] = a if q["side"] == "Away" else h
        eid = q["event_id"]
        if eid.startswith("MANUAL:") and eid.endswith(":" + original):
            q["event_id"] = eid[:-len(original)] + normalized
    return audit


# ------------------------------------------------------------------ authority, verification
def registry_authority():
    """Release registry (roles, wagering authorization) from the bundled migrations, in a temporary database."""
    from gambling.db.migrate import apply_migrations, connect
    from gambling.scoring.sheet import Authority
    with tempfile.TemporaryDirectory() as d:
        con = connect(Path(d) / "registry.sqlite")
        try:
            apply_migrations(con)
            return Authority.from_connection(con)
        finally:
            con.close()


def verify_package(root: Path) -> dict:
    """Every packaged file against PACKAGE_MANIFEST.json, then the frozen releases' own pins and V3 hashes."""
    root = Path(root)
    man = json.loads((root / MANIFEST_NAME).read_text(encoding="utf-8"))
    failures = []
    for f in man["files"]:
        p = root / f["path"]
        if not p.is_file():
            failures.append({"path": f["path"], "problem": "MISSING"})
        elif _sha(p) != f["sha256"] or p.stat().st_size != f["bytes"]:
            failures.append({"path": f["path"], "problem": "MODIFIED"})
    listed = {f["path"] for f in man["files"]} | {MANIFEST_NAME}
    extra = sorted(str(p.relative_to(root)).replace("\\", "/") for p in root.rglob("*")
                   if p.is_file() and "__pycache__" not in p.parts
                   and str(p.relative_to(root)).replace("\\", "/") not in listed)
    releases = {}
    for m in ("R4", "R3"):
        try:
            fm.verify_release(m)
            releases[m] = "VERIFIED"
        except (ValueError, OSError) as exc:
            releases[m] = f"FAILED: {exc}"
    try:
        fm.load_v3()
        releases["V3"] = "VERIFIED"
    except (ValueError, OSError) as exc:
        releases["V3"] = f"FAILED: {exc}"
    hist = root / man["history"]["path"]
    hist_ok = hist.is_file() and _sha(hist) == man["history"]["sha256"]
    ok = not failures and all(v == "VERIFIED" for v in releases.values()) and hist_ok
    return dict(ok=ok, files_checked=len(man["files"]), failures=failures, unlisted_files=extra,
                releases=releases, history=dict(path=man["history"]["path"], verified=hist_ok,
                                                last_date=man["history"]["last_date"]),
                source_commit=man["source"]["git_commit"])


def compare_previous_run(previous: Path, slate: str, rows: list[dict]) -> tuple[list[dict], str]:
    """Compare same-slate snapshots without rewriting either run or treating missing EV as zero."""
    previous = Path(previous)
    manifest_path = previous / "run_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source = previous / "all_scored.csv"
    if manifest.get("slate") != slate:
        raise RuntimeInputError("previous run must be for the same slate")
    if manifest.get("all_scored_sha256") != _sha(source):
        raise RuntimeInputError("previous all_scored.csv hash mismatch")
    with source.open(newline="", encoding="utf-8") as f:
        old = list(csv.DictReader(f))

    def index(data):
        out = {}
        for row in data:
            # Team matchup plus same slate handles manual vs captured event IDs.
            k = (row["Game"], row["Market"], row["Side"], row["Release ID"], row["Signal Class"])
            if k in out:
                raise RuntimeInputError("ambiguous duplicate row in snapshot: " + repr(k))
            out[k] = row
        return out

    def num(row, field):
        if row is None or row.get(field) in (None, "", "UNAVAILABLE"):
            return None
        value = float(row[field])
        if not math.isfinite(value):
            raise RuntimeInputError("non-finite comparison value")
        return value

    A, B = index(old), index(rows)
    result = []
    for k in sorted(A.keys() | B.keys()):
        a, b = A.get(k), B.get(k)
        if a and b and _utc(a["Quote As-Of UTC"], "previous quote") >= _utc(b["Quote As-Of UTC"], "current quote"):
            raise RuntimeInputError("previous quote must precede current quote")
        al, bl = num(a, "Line"), num(b, "Line")
        ao, bo = num(a, "American Odds"), num(b, "American Odds")
        ae, be = num(a, "EV (per 1u risked)"), num(b, "EV (per 1u risked)")
        status = ("NEW" if a is None else "REMOVED" if b is None else
                  "CHANGED_LINE" if al != bl else "CHANGED_PRICE" if ao != bo else "UNCHANGED")
        signal = ("NEW_POSITIVE" if be is not None and be > 0 and (ae is None or ae <= 0) else
                  "NO_LONGER_POSITIVE" if ae is not None and ae > 0 and (be is None or be <= 0) else
                  "STILL_POSITIVE" if be is not None and be > 0 else "NOT_POSITIVE")
        result.append({"Game": k[0], "Market": k[1], "Side": k[2], "Release ID": k[3],
                       "Signal Class": k[4], "Previous Line": al, "Current Line": bl,
                       "Previous Odds": ao, "Current Odds": bo, "Previous EV": ae, "Current EV": be,
                       "EV Change": be-ae if ae is not None and be is not None else None,
                       "Status": status, "Signal Change": signal,
                       "Previous Quote UTC": a and a["Quote As-Of UTC"], "Current Quote UTC": b and b["Quote As-Of UTC"]})
    return result, _sha(manifest_path)


# ------------------------------------------------------------------ scoring
def score(quotes: Path, out: Path, history: Path, as_of_utc: Optional[str] = None, date: Optional[str] = None,
          verification: str = "PROVISIONAL", note: str = "", scored_utc: Optional[str] = None,
          authority=None, dunks_probabilities: Optional[Path] = None, previous_run: Optional[Path] = None, hoops_probabilities: Optional[Path] = None,
          *, accounts_db: Optional[Path] = None, scoring_db: Optional[Path] = None,
          results_db: Optional[Path] = None, basketball_reference: bool = False) -> dict:
    """Score one manually supplied board with frozen R4 + R3 and the V3 layer; write the full-market workbook."""
    quotes, out, history = Path(quotes), Path(out), Path(history)
    if verification not in ("VERIFIED", "PROVISIONAL"):
        raise RuntimeInputError("verification must be VERIFIED or PROVISIONAL")
    if quotes.suffix.lower() == ".csv":
        if not date:
            raise RuntimeInputError("--date is required with a capture quotes.csv")
        games, cap, slate = quotes_from_capture(quotes, date)
        note = note or "capture quotes.csv"
    elif quotes.suffix.lower() == ".json":
        if not as_of_utc:
            raise RuntimeInputError("--as-of (UTC time the lines were read) is required with a quotes JSON")
        games, cap, slate = quotes_from_json(quotes, as_of_utc, allow_incomplete=True)
        if date and date != slate:
            raise RuntimeInputError(f"--date {date} but the quotes are for {slate}")
        note = note or "manually supplied quotes JSON (lines and time user-asserted)"
    else:
        raise RuntimeInputError("quotes must be a .json or a capture .csv")
    if scoring_db is not None and accounts_db is None:
        raise RuntimeInputError("scoring database requires a separate accounts database")
    actual = None
    cash_cutoff = None
    if accounts_db is not None:
        if not cap:
            raise RuntimeInputError("cannot attach cash history without quote timestamps")
        if scoring_db is not None and Path(scoring_db).resolve() == Path(accounts_db).resolve():
            raise RuntimeInputError("accounts and scoring must use separate databases")
        cash_cutoff = min(_utc(q["snapshot_as_of_utc"], "quote timestamp") for q in cap)
        actual = fmp.actual_attributable(accounts_db, scoring_db, settled_through_utc=cash_cutoff)
    refresh = None
    captures = []
    if results_db is not None and basketball_reference:
        raise RuntimeInputError("choose one results provider: ESPN or Basketball-Reference")
    if results_db is not None:
        import sqlite3
        from contextlib import closing
        from gambling.db import connect
        from gambling.results import espn

        results_db = Path(results_db)
        if not results_db.is_file() or (accounts_db and results_db.resolve() == Path(accounts_db).resolve()):
            raise RuntimeInputError("results refresh requires an existing initialized history database separate from accounts")
        through = (Date.fromisoformat(slate) - timedelta(days=1)).isoformat()
        try:
            with closing(connect(results_db)) as con:
                feed, checked = espn.refresh_nba_history(con, history, through)
        except (espn.ResultsError, OSError, ValueError, sqlite3.Error) as exc:
            raise RuntimeInputError(f"BLOCKED: history refresh: {exc}") from exc
        refresh = dict(mode="ESPN_REFRESH", through=through, base_sha256=_sha(history),
                       rows_added=len(feed["rows"]), checks=checked)
    elif basketball_reference:
        from gambling.results import basketball_reference as bref, espn
        through = (Date.fromisoformat(slate) - timedelta(days=1)).isoformat()
        try:
            feed, captures = bref.refresh_nba_history(history, through)
        except (bref.ResultsError, OSError, ValueError) as exc:
            raise RuntimeInputError(f"BLOCKED: Basketball-Reference history refresh: {exc}") from exc
        refresh = dict(mode="BASKETBALL_REFERENCE_MONTHLY", through=through, base_sha256=_sha(history),
                       rows_added=len(feed["rows"]), duplicates=len(feed["duplicates"]),
                       unknown_teams=feed["unknown_teams"],
                       alias_corrections=feed["alias_corrections"],
                       split_team_identities=feed["split_team_identities"], checks=[
                           dict(month=c.requested_month, url=c.url, retrieved_utc=c.retrieved_utc,
                                body_sha256=c.body_sha256, bytes=len(c.body)) for c in captures])
    with open(history, newline="", encoding="utf-8") as f:
        historical = list(csv.DictReader(f))
        last = max(r["date"] for r in historical)
    known = {r[k] for r in historical for k in ("away", "home")}
    clippers_aliases = {"LA Clippers", "Los Angeles Clippers"}
    split_identity = clippers_aliases <= known
    blocked_identity = []
    if quotes.suffix.lower() == ".json" and split_identity:
        blocked_identity = [
            q for q in cap if clippers_aliases.intersection(q["description"].split(" @ "))
        ]
        blocked_matchups = {q["description"] for q in blocked_identity}
        for q in blocked_identity:
            q["quote_status"] = "BLOCKED_SPLIT_TEAM_IDENTITY"
        cap = [q for q in cap if q["description"] not in blocked_matchups]
        games = [g for g in games if g[1] not in blocked_matchups]
    identity_audit = normalize_team_identity(games, cap, known) if quotes.suffix.lower() == ".json" else []
    identity_warning = ("Split Clippers history: frozen history preserved for reproducibility; "
                        "derived team history reconciliation pending; forecasts may be affected indirectly") if split_identity else None
    if last >= slate:
        raise RuntimeInputError(f"history ends {last}, not before the slate {slate}")
    out.mkdir(parents=True, exist_ok=False)
    inputs = out / "inputs"
    inputs.mkdir()
    if refresh is not None:
        derived = inputs / f"nba_history_through_{through}.csv"
        espn.write_nba_history(history, feed["rows"], derived)
        if basketball_reference:
            for capture in captures:
                (inputs / f"basketball_reference_{capture.requested_month}.html").write_bytes(capture.body)
        history = derived
        last = max([last, *(row["date"] for row in feed["rows"])])
    qjson = inputs / f"{slate}_nba_quotes.json"
    qjson.write_bytes(json.dumps(games, indent=2).encode("utf-8"))
    (inputs / ("supplied_" + quotes.name)).write_bytes(quotes.read_bytes())
    if identity_audit:
        (inputs / "team_identity_audit.json").write_text(json.dumps(identity_audit, indent=2), encoding="utf-8")
    scored_utc = scored_utc or datetime.now(timezone.utc).isoformat(timespec="seconds")
    authority = authority if authority is not None else registry_authority()

    r4f = fm.run_frozen("R4", qjson, history) if games else []          # frozen scorer refuses history > 7 days stale
    try:
        r3f, r3_status = (fm.run_frozen("R3", qjson, history), "SCORED (pinned release verified; not wager-authorized)") if games else ([], "NOT SCORED: no complete games")
    except (ValueError, RuntimeError, OSError) as exc:
        r3f, r3_status = None, f"BLOCKED: R3_UNAVAILABLE: {type(exc).__name__}: {str(exc)[:300]}"
    for name, rows in (("forecasts_r4.csv", r4f), ("forecasts_r3.csv", r3f)):
        if rows:
            with open(out / name, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(rows)

    v3, cfg = fm.load_v3()
    segs = fm.v27_segments()
    snap = dict(games=games, forecasts={"R4": r4f, "R3": r3f}, capture=cap,
                shas=dict(history=_sha(history), capture=_sha(quotes)))
    rows, lines = fmp.build_rows(snap, "A", verification, note, v3, cfg, segs, None, actual, scored_utc, authority)
    incomplete = [q for q in cap if q["quote_status"] in ("MISSING_QUOTE", "BLOCKED_INCOMPLETE_GAME")]
    partial_games = []
    partial_cap = []
    if incomplete:
        for game in sorted({q["description"] for q in incomplete}):
            by = {(q["market"], q["side"]): q for q in incomplete if q["description"] == game}
            away, home = game.split(" @ ")
            def price(m, side):
                return by[(m, side)]["odds_american"]
            sp, total = by[("Spread", "Away")]["line"], by[("Total", "Over")]["line"]
            g = [slate, game, away, home, sp, price("Spread", "Away"), price("Spread", "Home"),
                 price("Moneyline", "Away"), price("Moneyline", "Home"), total, price("Total", "Over"), price("Total", "Under")]
            available = set()
            for m, sides, required in (("Spread", ("Away", "Home"), g[4:7]),
                                       ("Moneyline", ("Away", "Home"), g[7:9]),
                                       ("Total", ("Over", "Under"), g[9:12])):
                if all(v is not None for v in required):
                    available.add(m)
                    for side in sides:
                        q = by[(m, side)]
                        q["quote_status"] = "AVAILABLE_PARTIAL_RESEARCH"
                        partial_cap.append(q)
            if available:
                partial_games.append(g)
    if partial_games:
        matchups = [(g[0], g[2], g[3]) for g in partial_games]
        forecasts = {}
        for model in ("R4", "R3"):
            forecasts[model] = fm.structural_forecasts(model, history, matchups)
        psnap = dict(games=partial_games, forecasts=forecasts, capture=partial_cap,
                     shas=dict(history=_sha(history), capture=_sha(quotes)))
        partial_rows, partial_lines = fmp.build_rows(psnap, "A", "PROVISIONAL", note, v3, cfg,
                                                   segs, None, None, scored_utc, None, partial=True)
        rows.extend(partial_rows)
        lines.extend(partial_lines)
    for q in incomplete + blocked_identity:
        if q["quote_status"] == "AVAILABLE_PARTIAL_RESEARCH":
            continue
        lines.append({"Snapshot": "A", "Verification": verification, "Tip CT": fmp._tip_ct(q["start_utc"]),
                      "Game": q["description"], "Market": q["market"], "Side": q["side"],
                      "Selection": q["selection"], "Line": q["line"], "American Odds": q["odds_american"],
                      "Quote As-Of UTC": q["snapshot_as_of_utc"], "Event ID": q["event_id"],
                      "Price ID": q.get("price_id", ""), "Quote Status": q["quote_status"],
                      "Source": q["source_variant"], "Attempt": q["source_attempt_id"]})
    dunks_count, dunks_sha = 0, None
    if dunks_probabilities is not None:
        raw = Path(dunks_probabilities).read_bytes()
        dunks_count = fmp.apply_dunks_probabilities(rows, json.loads(raw))
        supplied = inputs / "dunks_probabilities.json"
        supplied.write_bytes(raw)
        dunks_sha = _sha(supplied)
    hoops_count, hoops_sha = 0, None
    if hoops_probabilities is not None:
        raw = Path(hoops_probabilities).read_bytes()
        hoops_count = fmp.apply_hoops_probabilities(rows, json.loads(raw))
        supplied = inputs / "hoops_probabilities.json"
        supplied.write_bytes(raw)
        hoops_sha = _sha(supplied)
    fmp.mark_groups(rows)
    mism = [r for r in rows if r["Native Tier Check"].startswith("MISMATCH")]
    not_replayed = sum(r["Native Tier Check"] == "NOT_REPLAYED" for r in rows)
    status = [dict(Item="Runtime", Value=RUNTIME_ID), dict(Item="Scored UTC", Value=scored_utc),
              dict(Item="Slate", Value=slate), dict(Item="Quotes", Value=f"{quotes.name} sha256 {_sha(quotes)}"),
              dict(Item="Quote basis", Value=f"{verification}: {note}"),
              dict(Item="History", Value=f"{history.name} through {last}; sha256 {_sha(history)}"),
              dict(Item="Champion", Value=f"{fm.RELEASE_ID['R4']} / {fm.R4_LABEL} (pinned manifest {fm.PINNED_MANIFEST['R4'][:16]} verified)" if games else "NOT SCORED: no complete games"),
              dict(Item="Challenger", Value=f"{fm.RELEASE_ID['R3']} / {fm.R3_LABEL}: {r3_status}"),
              dict(Item="Probability framework", Value=f"{fm.V3_RELEASE_ID} / {fm.V3_LABEL} (code {fm.V3_CODE_SHA[:16]}, config {fm.V3_CONFIG_SHA[:16]})"),
              dict(Item="Authority", Value="release registry built from the bundled migrations, at quote time"),
              dict(Item="EV convention", Value="EV (per 1u risked) = unconditional push-aware b*P(Win) - P(Loss); conditional EV and frozen scorer EV kept beside it"),
              dict(Item="V27 tier rule cross-check (V3 vs native scorer)", Value=f"{len(rows) - len(mism) - not_replayed} match, {len(mism)} mismatch, {not_replayed} not replayed"),
              dict(Item="Adjusted Kelly", Value="Shadow only (native frozen optimizer on its own contracts); not certified"),
              dict(Item="Dunks & Threes", Value=f"{dunks_count} rows matched; supplied probabilities uncertified; SHA256 {dunks_sha}" if dunks_sha else fmp.DUNKS_STATUS),
              dict(Item="Hoops", Value=f"{hoops_count} rows matched; supplied probabilities uncertified; SHA256 {hoops_sha}" if hoops_sha else fmp.HOOPS_STATUS),
              dict(Item="Open exposure", Value=(
                  "UNKNOWN: current account coverage does not reach the quote time (not zero)" if actual is None else
                  (f"{actual['exposure']['status']}; {actual['exposure']['open_count']} open NBA tickets; ${actual['exposure']['risk']:.2f} risk"
                   if actual.get("exposure", {}).get("status") == "COVERED" else
                   f"{actual.get('exposure', {}).get('status', 'UNKNOWN')}: current open exposure unavailable"))),
              dict(Item="Actual P&L", Value="UNAVAILABLE: separate accounts database not supplied" if actual is None else
                   f"{actual['attribution_status']}; accounts run {actual['run_id']}; settlements through {cash_cutoff}; "
                   f"{len(actual['by_segment'])} verified release/market/tier groups"),
              dict(Item="Promotion", Value="None. No coefficients, thresholds, calibration or sizing authority changed.")]
    status.append(dict(Item="History verification", Value=(
        f"Basketball-Reference checked through {refresh['through']}; {refresh['rows_added']} finals appended"
        if refresh and refresh["mode"] == "BASKETBALL_REFERENCE_MONTHLY" else
        f"ESPN checked through {refresh['through']}; {refresh['rows_added']} finals appended" if refresh else
        "OFFLINE: supplied history snapshot; no live results refresh was run")))
    if blocked_identity:
        matchups = sorted({q["description"] for q in blocked_identity})
        status.append(dict(Item="Blocked team identities", Value=", ".join(matchups)))
    if identity_warning:
        status.append(dict(Item="Historical identity warning", Value=identity_warning))
    status.append(dict(Item="Incomplete games", Value=f"{len({q['description'] for q in incomplete})} excluded from native scoring; {len(partial_games)} evaluated as partial research; missing markets unavailable"))
    book = out / f"NBA_BETSHEET_{slate}_{scored_utc[:19].replace(':', '').replace('-', '')}.xlsx"
    changes, previous_sha = compare_previous_run(previous_run, slate, rows) if previous_run is not None else ([], None)
    if previous_sha:
        status.append(dict(Item="Previous run manifest SHA256", Value=previous_sha))
        with open(out / "line_changes.csv", "w", newline="", encoding="utf-8") as f:
            if changes:
                w = csv.DictWriter(f, fieldnames=list(changes[0]), lineterminator="\n")
                w.writeheader(); w.writerows(changes)
    lines.sort(key=lambda row: (row["Tip CT"], row["Game"]))
    fmp.attach_windows(rows, actual)
    fmp.write_workbook(book, rows, lines, changes, fmp.pnl_rows(segs, None, actual), status)
    with open(out / "all_scored.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fmp.delivery_columns(rows), extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    manifest = dict(runtime=RUNTIME_ID, slate=slate, scored_utc=scored_utc, quotes=str(quotes),
                    quotes_sha256=_sha(quotes), scorer_quotes_sha256=_sha(qjson), history=str(history),
                    history_sha256=_sha(history), history_last_date=last, verification=verification,
                    releases=dict(R4=fm.RELEASE_ID["R4"], R3=fm.RELEASE_ID["R3"], V3=fm.V3_RELEASE_ID),
                    r3_status=r3_status, rows=len(rows), tier_mismatches=len(mism),
                    team_identity_corrections=identity_audit, historical_identity_warning=identity_warning, complete_games=len(games), incomplete_games=len({q["description"] for q in incomplete}),
                    missing_quote_sides=sum(q["quote_status"] == "MISSING_QUOTE" for q in incomplete),
                    blocked_identity_games=sorted({q["description"] for q in blocked_identity}),
                    partial_research_games=len(partial_games), native_tiers_not_replayed=not_replayed,
                    positive_ev_rows=sum(r["EV (per 1u risked)"] > 0 for r in rows),
                    production_qualified=sum(r["Production Qualification"].startswith("PRODUCTION") for r in rows),
                    workbook=book.name, workbook_sha256=_sha(book), all_scored_sha256=_sha(out / "all_scored.csv"))
    manifest["history_check"] = refresh or {"mode": "OFFLINE_SNAPSHOT"}
    if actual is not None:
        manifest.update(accounts_run_id=actual["run_id"], actual_settled_through_utc=cash_cutoff,
                        actual_attribution_status=actual["attribution_status"],
                        actual_market_groups=len(actual["by_market"]),
                        actual_raw_market_groups=len(actual.get("raw_by_market", {})),
                        actual_segment_groups=len(actual["by_segment"]),
                        exposure=actual.get("exposure"))
    if previous_sha is not None:
        manifest.update(previous_run_manifest_sha256=previous_sha, line_changes_sha256=_sha(out / "line_changes.csv"), comparison_rows=len(changes))
    if hoops_sha is not None:
        manifest.update(hoops_probabilities_sha256=hoops_sha, hoops_matched_rows=hoops_count)
    if dunks_sha is not None:
        manifest.update(dunks_probabilities_sha256=dunks_sha, dunks_matched_rows=dunks_count)
    (out / "run_manifest.json").write_bytes(json.dumps(manifest, indent=2).encode("utf-8"))
    return dict(manifest=manifest, rows=rows, workbook=book)


# ------------------------------------------------------------------ command line
TEST_MODULES = ["tests.test_nba_adapter", "tests.test_pipeline_nba", "tests.test_nba_fullmarket",
                "tests.test_nba_r3_integration", "tests.test_nba_consolidated_golden", "tests.test_migration_0010_nba_r3",
                "tests.test_nba_runtime", "tests.test_basketball_reference"]


def main(root: Optional[Path] = None, argv=None) -> int:
    ap = argparse.ArgumentParser(prog="nba_runtime.py", description="Offline NBA R4/R3/V3 scoring runtime")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify", help="check every packaged file and the frozen release pins")
    s = sub.add_parser("score", help="score a manually supplied board and write the full-market workbook")
    s.add_argument("--quotes", required=True, help="quotes .json (scorer format) or capture quotes.csv")
    s.add_argument("--as-of", help="UTC time the lines were read (required for .json), e.g. 2026-11-28T17:17:00Z")
    s.add_argument("--date", help="slate date (required for capture .csv)")
    history_mode = s.add_mutually_exclusive_group()
    history_mode.add_argument("--results-db", type=Path, help="initialized history SQLite for mandatory ESPN check")
    history_mode.add_argument("--basketball-reference", action="store_true",
                              help="refresh monthly Basketball-Reference schedules and preserve raw HTML in the run")
    history_mode.add_argument("--offline", action="store_true", help="replay a supplied history snapshot without fetching")
    s.add_argument("--history", help="history CSV (default: the packaged history)")
    s.add_argument("--out", help="new output folder (default: runs/<slate>_<time>)")
    s.add_argument("--verification", default="PROVISIONAL", choices=["VERIFIED", "PROVISIONAL"])
    s.add_argument("--note", default="")
    s.add_argument("--dunks-probabilities", help="JSON array of documented selection-level pregame probabilities")
    s.add_argument("--hoops-probabilities", help="JSON array of documented Hoops selection-level pregame probabilities")
    s.add_argument("--accounts-db", type=Path, help="separate reconciled accounts SQLite file (read-only)")
    s.add_argument("--scoring-db", type=Path, help="observed scoring SQLite file for strict release/tier links (read-only)")
    s.add_argument("--previous-run", help="previous same-slate runtime output directory for line/EV comparison")
    s.add_argument("--skip-verify", action="store_true", help="do not run 'verify' first (not recommended)")
    sub.add_parser("test", help="run the bundled NBA regression tests")
    a = ap.parse_args(argv)
    root = Path(root) if root else None
    if a.cmd == "verify":
        if root is None or not (root / MANIFEST_NAME).is_file():
            print("verify runs inside an exported package (PACKAGE_MANIFEST.json not found)")
            return 2
        res = verify_package(root)
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1
    if a.cmd == "test":
        import unittest
        suite = unittest.defaultTestLoader.loadTestsFromNames(TEST_MODULES)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    print(DEPRECATION, file=sys.stderr)
    man = json.loads((root / MANIFEST_NAME).read_text(encoding="utf-8")) if root and (root / MANIFEST_NAME).is_file() else None
    if man and not a.skip_verify:
        res = verify_package(root)
        if not res["ok"]:
            print(json.dumps(res, indent=2))
            print("package verification failed; not scoring")
            return 1
    history = Path(a.history) if a.history else (root / man["history"]["path"] if man else None)
    if history is None:
        ap.error("--history is required outside a package")
    if not man and not (a.results_db or a.basketball_reference or a.offline):
        ap.error("choose --results-db, --basketball-reference, or --offline")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = Path(a.out) if a.out else (root or Path.cwd()) / "runs" / f"{a.date or 'slate'}_{stamp}"
    try:
        res = score(Path(a.quotes), out, history, a.as_of, a.date, a.verification, a.note,
                    dunks_probabilities=Path(a.dunks_probabilities) if a.dunks_probabilities else None,
                    previous_run=Path(a.previous_run) if a.previous_run else None,
                    hoops_probabilities=Path(a.hoops_probabilities) if a.hoops_probabilities else None,
                    accounts_db=a.accounts_db, scoring_db=a.scoring_db, results_db=a.results_db,
                    basketball_reference=a.basketball_reference)
    except RuntimeInputError as exc:
        print(f"input rejected: {exc}")
        return 2
    print(json.dumps({k: v for k, v in res["manifest"].items()}, indent=2))
    print(f"workbook: {res['workbook']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(__file__).resolve().parents[2]))
