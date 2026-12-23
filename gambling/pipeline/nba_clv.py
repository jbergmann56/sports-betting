"""NBA closing observations. Read-only comparisons, separate from scoring and cash."""
import csv
import hashlib
import json
import math
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

from gambling.bovada import fetch_board
from gambling.bovada.parse import parse_feed
from gambling.bovada.transport import feed_events
from gambling.config import default_paths
from gambling.db.ingest import IngestError, load_capture
from .common import CENTRAL, git_commit, sha
from .run_archive import seal, verify

WINDOW = timedelta(minutes=10)
stamp = datetime.fromisoformat
KEY = ("event_id", "market", "side")
EVIDENCE = ("quote_id", "price_id", "market_id", "outcome_id", "batch_id", "attempt_id",
            "quote_captured_utc", "received_utc", "line", "odds_american", "body_sha256", "url")


def valid(q):
    odds = q["odds_american"]
    return (q["verified"] and q["physical_game"] and q["pregame_quote"] and q["period"] == "Game"
            and q["quote_status"] == "OFFERED_PREGAME" and all(q[k] for k in EVIDENCE[:4])
            and odds and math.isfinite(odds) and abs(odds) >= 100
            and (q["line"] is None if q["market"] == "Moneyline"
                 else q["line"] is not None and math.isfinite(q["line"]))
            and stamp(q["quote_captured_utc"]) <= stamp(q["received_utc"]) < stamp(q["start_utc"]))


def implied(odds):
    return 100 / (100 + odds) if odds > 0 else -odds / (100 - odds)


def compare(original, observations, now):
    """Use the last pre-tip snapshot, never shop backwards for a matching line."""
    if not valid(original):
        return dict(status="UNVERIFIED_ORIGINAL")
    tip = stamp(original["start_utc"])
    if now < tip:
        return dict(status="PENDING")
    candidates = []
    for q in observations:
        if any(q[k] != original[k] for k in KEY) or q["period"] != "Game":
            continue
        received = stamp(q["received_utc"])
        if received >= tip or received <= stamp(original["received_utc"]):
            continue
        if (any(q[k] != original[k] for k in ("away", "home"))
                or not q["start_utc"] or stamp(q["start_utc"]) != tip):
            return dict(status="IDENTITY_OR_TIP_CONFLICT")
        observed = stamp(q["quote_captured_utc"])
        if observed > received:
            return dict(status="INVALID_TIMESTAMP")
        if observed > stamp(original["quote_captured_utc"]):
            candidates.append(q)
    if not candidates:
        return dict(status="NO_LATER_PRETIP_QUOTE")
    latest = max(stamp(q["quote_captured_utc"]) for q in candidates)
    if tip - latest > WINDOW:
        return dict(status="OUTSIDE_CLOSE_WINDOW")
    last = [q for q in candidates if stamp(q["quote_captured_utc"]) == latest]
    if len({(q["line"], q["odds_american"], q["price_id"], q["quote_status"]) for q in last}) > 1:
        return dict(status="CONFLICTING_CLOSE")
    q = max(last, key=lambda r: stamp(r["received_utc"]))
    if not valid(q) or q["selection"] != original["selection"]:
        return dict(status="UNVERIFIED_OR_UNAVAILABLE_CLOSE")
    result = {"close_" + k: q.get(k) for k in EVIDENCE}
    result["seconds_to_tip"] = (tip - latest).total_seconds()
    if q["line"] != original["line"]:
        direction = -1 if q["side"] == "Over" else 1
        return dict(result, status="LINE_MOVED", points_better=direction * (original["line"] - q["line"]))
    delta = 100 * (implied(q["odds_american"]) - implied(original["odds_american"]))
    return dict(result, status="MATCHED", implied_change_pp=round(delta, 6))


def originals(db, day):
    return [dict(r) for r in db.execute("""
        SELECT s.run_key,s.row_no,s.event_id,s.away,s.home,s.start_time_utc,s.market,s.side,
               s.selection,s.line,s.american_odds,s.quote_id,s.quote_as_of_utc,s.model_release_id,
               s.original_tier,s.release_role,s.model_status,s.ev,p.manifest_sha256,p.started_utc,
               json_extract(p.manifest_json,'$.inputs.board.source_kind') AS source_kind,
               json_extract(s.row_json,'$.quote_status') AS quote_status,
               json_extract(s.row_json,'$.bookmaker') AS bookmaker
        FROM pipeline_sheet_rows s JOIN pipeline_runs p USING(run_key)
        WHERE p.sport='NBA' AND p.slate_date=? AND s.market IN ('Spread','Moneyline','Total')
        ORDER BY s.start_time_utc,s.run_key,s.row_no""", (str(day),))]


def evidence(db, entries):
    cache = {}
    by = defaultdict(list)
    for event in sorted({r["event_id"] for r in entries if r["event_id"]}):
        for row in db.execute("""
            SELECT q.*,f.url,f.body_sha256,f.snapshot_as_of_utc,f.outcome,
                   f.received_utc AS response_time,b.capture_dir,b.manifest_sha256,b.board_sha256
            FROM quote_observations q JOIN fetch_attempts f ON f.attempt_id=q.attempt_id
            JOIN fetch_runs b ON b.run_id=f.run_id AND b.batch_id=q.batch_id
            JOIN capture_batches c ON c.batch_id=q.batch_id
            WHERE q.game_key=? AND q.sport='NBA' AND c.source_name='BOVADA_PUBLIC_EVENT_FEED'
            AND q.event_id=? AND q.period='Game'""", ("NBA:BOVADA:" + event, event)):
            q = dict(row)
            batch = q["batch_id"]
            if batch not in cache:
                try:
                    cap = load_capture(Path(q["capture_dir"]))
                    cache[batch] = {}
                    if (cap.run_id == batch and cap.manifest_sha256 == q["manifest_sha256"]
                            and cap.board_sha256 == q["board_sha256"]
                            and cap.manifest["sports"]["NBA"]["status"] == "OK"):
                        cache[batch] = {a["attempt_id"]: a for a in cap.attempts}
                except (IngestError, OSError, ValueError, KeyError):
                    cache[batch] = {}
            attempt = cache[batch].get(q["attempt_id"], {})
            q["verified"] = (all(attempt.get(k) == q[k] for k in
                                 ("body_sha256", "url", "received_utc", "snapshot_as_of_utc"))
                             and q["outcome"] == "OK" and q["body_sha256"]
                             and urlparse(q["url"]).hostname in ("www.bovada.lv", "bovada.lv")
                             and q["received_utc"] == q["response_time"]
                             and q["quote_captured_utc"] == q["snapshot_as_of_utc"])
            by[tuple(q[k] for k in KEY)].append(q)
    return by


def grade(row, history, now):
    if (row["source_kind"] != "PUBLIC_FEED_CAPTURE" or row["bookmaker"] != "Bovada"
            or row["quote_status"] != "OFFERED_PREGAME" or not row["start_time_utc"]
            or stamp(row["started_utc"]) >= stamp(row["start_time_utc"])):
        return dict(row, status="UNVERIFIED_ORIGINAL")
    matches = [q for q in history if row["quote_id"] == "BOVADA:" + str(q["price_id"])
               and row["quote_as_of_utc"] == q["quote_captured_utc"]
               and row["american_odds"] == q["odds_american"]
               and row["start_time_utc"] == q["start_utc"]
               and all(row[k] == q[k] for k in ("away", "home", "selection", "line"))
               and stamp(q["received_utc"]) <= stamp(row["started_utc"])]
    if len(matches) != 1:
        return dict(row, status="AMBIGUOUS_OR_MISSING_ORIGINAL")
    original = matches[0]
    source = {"original_" + k: original[k] for k in EVIDENCE}
    return {**row, **source, **compare(original, history, now)}


def feed_verdict(records):
    """Audit event state independently of quote grading. Never pick a replacement price."""
    usable = [r for r in records if r["state"] == "ELIGIBLE"]
    conflict = disagreement = False
    for live in (r for r in usable if r["live"]):
        for pre in (r for r in usable if not r["live"]):
            delta = stamp(pre["snapshot_as_of_utc"]) - stamp(live["snapshot_as_of_utc"])
            # Pregame followed by live on a later pull is a normal transition.
            if live["batch_id"] == pre["batch_id"] or delta.total_seconds() >= 0:
                conflict = True
            if live["last_modified_utc"] and pre["last_modified_utc"]:
                modified = stamp(pre["last_modified_utc"]) - stamp(live["last_modified_utc"])
                disagreement |= delta.total_seconds() * modified.total_seconds() < 0
    if conflict:
        status = "FEED_STATUS_CONFLICT"
    elif any(r["state"] == "UNVERIFIED" for r in records):
        status = "UNVERIFIED"
    elif not usable:
        status = "NO_EVIDENCE"
    elif len({r["variant"] for r in usable}) == 1:
        status = "SINGLE_SOURCE"
    else:
        status = "NO_CONFLICT"
    return dict(feed_status=status, modification_order_disagrees=disagreement)


def inspect_variant(attempt, targets):
    """Check the archived response against its ingested receipt once for all due events."""
    records = {}
    fields = ("batch_id", "attempt_id", "variant", "url", "body_sha256", "received_utc",
              "snapshot_as_of_utc", "cdn_age_seconds")
    for event in targets:
        records[event] = dict({k: attempt[k] for k in fields}, state="UNVERIFIED",
                              live=None, last_modified_utc=None)
    try:
        if (attempt["outcome"] != "OK" or not attempt["body_file"]
                or urlparse(attempt["url"]).hostname not in ("www.bovada.lv", "bovada.lv")):
            return records
        observed, received = map(stamp, (attempt["snapshot_as_of_utc"], attempt["received_utc"]))
        if not observed.tzinfo or not received.tzinfo or observed > received:
            return records
        body = (Path(attempt["capture_dir"]) / attempt["body_file"]).read_bytes()
        if hashlib.sha256(body).hexdigest() != attempt["body_sha256"]:
            return records
        payload = json.loads(body)
        events = parse_feed(payload, "NBA", observed)
        flags = {str(e.get("id")): e.get("live") for e in feed_events(payload)}
        for event, (away, home, tip) in targets.items():
            record = records[event]
            matches = [e for e in events if e.event_id == event]
            if not matches:
                record["state"] = "ABSENT"
                continue
            if len(matches) != 1:
                continue
            e = matches[0]
            record.update(live=flags.get(event), last_modified_utc=e.last_modified_utc)
            if (not isinstance(record["live"], bool) or (e.away, e.home) != (away, home)
                    or not e.start_utc or stamp(e.start_utc) != tip):
                continue
            record["state"] = ("LATE" if received >= tip else
                               "STALE" if observed < tip - WINDOW else "ELIGIBLE")
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError):
        # A damaged secondary variant must not suppress the rest of the report.
        return records
    return records


def audit_feeds(db, entries, now):
    targets = {r["event_id"]: (r["away"], r["home"], stamp(r["start_time_utc"]))
               for r in entries if r["event_id"] and r["start_time_utc"]
               and r["source_kind"] == "PUBLIC_FEED_CAPTURE" and r["bookmaker"] == "Bovada"
               and stamp(r["start_time_utc"]) - WINDOW <= now}
    if not targets:
        return {}
    tips = [t[2] for t in targets.values()]
    evidence_by_event = {event: [] for event in targets}
    for attempt in db.execute("""
        SELECT f.*, b.capture_dir, b.batch_id, b.started_utc
        FROM fetch_attempts f JOIN fetch_runs b ON b.run_id=f.run_id
        JOIN capture_batches c ON c.batch_id=b.batch_id
        WHERE f.sport='NBA' AND c.source_name='BOVADA_PUBLIC_EVENT_FEED'
        AND f.received_utc>=? AND f.received_utc<=? AND b.started_utc<?
        ORDER BY f.received_utc, f.attempt_id""",
        ((min(tips) - WINDOW).isoformat(), now.isoformat(), max(tips).isoformat())):
        due_events = {k: v for k, v in targets.items()
                      if stamp(attempt["started_utc"]) < v[2]
                      and stamp(attempt["received_utc"]) >= v[2] - WINDOW
                      and attempt["purpose"] in ("league_board", "event_recovery:" + k)}
        if due_events:
            for event, row in inspect_variant(attempt, due_events).items():
                evidence_by_event[event].append(row)
    return {event: dict(**feed_verdict(records), responses=records)
            for event, records in evidence_by_event.items()}


def game_coverage(rows):
    """Count distinct games, never model rows. Only public entries form the denominator."""
    public = [r for r in rows if r["source_kind"] == "PUBLIC_FEED_CAPTURE"
              and r["bookmaker"] == "Bovada" and r["event_id"]]
    games = {r["event_id"] for r in public}
    pending = {r["event_id"] for r in public if r["status"] == "PENDING"}
    usable = [r for r in public if r["status"] in ("MATCHED", "LINE_MOVED")]
    covered = {r["event_id"] for r in usable}
    clean = {r["event_id"] for r in usable if r["feed_status"] == "NO_CONFLICT"}
    return dict(public_games=len(games), pending=len(pending), covered=len(covered),
                conflict_free=len(clean), missing=sorted(games - pending - covered))


def report(paths, day, now, capture=None):
    with closing(sqlite3.connect(paths.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        entries = originals(db, day)
        by = evidence(db, entries)
        rows = [grade(r, by[tuple(r[k] for k in KEY)], now) for r in entries]
        feeds = audit_feeds(db, entries, now)
        selected = {(q["event_id"], q["attempt_id"]) for history in by.values() for q in history}
        for event, audit in feeds.items():
            for response in audit["responses"]:
                response["selected"] = (event, response["attempt_id"]) in selected
    for row in rows:
        audit = feeds.get(row["event_id"], {})
        row["feed_status"] = audit.get("feed_status", "NOT_CHECKED")
        row["modification_order_disagrees"] = audit.get("modification_order_disagrees")
    out = paths.data_dir / "reports" / "nba-clv" / str(day) / now.strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True, exist_ok=False)
    columns = list(dict.fromkeys(k for r in rows for k in r)) or ["status"]
    for key in [*("close_" + k for k in EVIDENCE), "seconds_to_tip", "points_better", "implied_change_pp"]:
        if key not in columns:
            columns.append(key)
    with (out/"clv.csv").open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    counts = Counter(r["status"] for r in rows)
    audit_file = out / "feed_audit.json"
    audit_file.write_text(json.dumps(feeds, indent=2), encoding="utf8")
    clean = [r for r in rows if r["status"] in ("MATCHED", "LINE_MOVED")
             and r["feed_status"] == "NO_CONFLICT"]
    summary = dict(slate=str(day), checked_utc=now.isoformat(), commit=git_commit(),
                   code_sha256=sha(Path(__file__)), window_seconds=int(WINDOW.total_seconds()),
                   capture=capture, model_rows=len(rows), events=len({r["event_id"] for r in rows}),
                   statuses=counts, game_coverage=game_coverage(rows),
                   source_runs=sorted({r["run_key"] for r in rows}),
                   csv_sha256=sha(out/"clv.csv"), feed_audit_sha256=sha(audit_file),
                   feed_status_by_event=Counter(v["feed_status"] for v in feeds.values()),
                   conflict_event_ids=sorted(k for k, v in feeds.items()
                                             if v["feed_status"] == "FEED_STATUS_CONFLICT"),
                   sensitivity=dict(events=len({r["event_id"] for r in clean}),
                                    statuses=Counter(r["status"] for r in clean)))
    (out/"report.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    seal(out)
    if verify(out)["status"] != "INTACT":
        raise ValueError("CLV report integrity failure")
    print(out, counts)
    return out


def last_report(paths, day, now):
    """Only a sealed report for this slate can acknowledge elapsed tips."""
    folder = paths.data_dir / "reports" / "nba-clv" / str(day)
    for path in sorted(folder.glob("*/report.json"), reverse=True):
        try:
            if verify(path.parent)["status"] != "INTACT":
                continue
            data = json.loads(path.read_text(encoding="utf8"))
            checked = stamp(data["checked_utc"])
            if data["slate"] == str(day) and checked.tzinfo and checked <= now:
                return checked
        except (ValueError, KeyError, TypeError, OSError):
            continue
    return None


def public_tips(entries):
    return {stamp(r["start_time_utc"]) for r in entries
            if r["source_kind"] == "PUBLIC_FEED_CAPTURE" and r["bookmaker"] == "Bovada"
            and r["quote_status"] == "OFFERED_PREGAME" and r["start_time_utc"]
            and stamp(r["started_utc"]) < stamp(r["start_time_utc"])}


def due(entries, now, reported_through=None):
    tips = public_tips(entries)
    return (any(now < tip <= now + WINDOW for tip in tips),
            any(tip <= now and (reported_through is None or reported_through < tip) for tip in tips))


def observe(paths):
    from gambling import cli
    run = fetch_board(["NBA"], paths.captures / "nba-clv")
    capture = dict(run_id=run.run_id, ok=run.ok, ingested=False)
    if run.ok:
        capture["ingested"] = cli.main(["ingest", str(run.run_dir)], paths) == 0
    return capture


def tick(paths):
    """One five-minute timer tick. Never creates a model run or changes the morning baseline."""
    import time
    now = datetime.now(timezone.utc)
    day = now.astimezone(CENTRAL).date()
    with closing(sqlite3.connect(paths.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        slots = {}
        late_slot = {}
        for d in (day - timedelta(days=1), day, day + timedelta(days=1)):
            entries = originals(db, d)
            slots[d] = due(entries, now, last_report(paths, d, now) if entries else None)
            # The normal :02/:07 timer fires about three minutes before most tips.
            # Pick a fixed follow-up independent of line, price or feed status.
            for tip in public_tips(entries):
                if 120 <= (tip - now).total_seconds() <= 190:
                    late_slot.setdefault(tip, set()).add(d)
    capture = None
    failed = False
    if any(pull for pull, _ in slots.values()):
        capture = observe(paths)
        failed = not capture["ingested"]
    for d, (pull, finish) in slots.items():
        if pull or finish:
            report(paths, d, datetime.now(timezone.utc), capture)
    if late_slot:
        tip = min(late_slot)
        delay = (tip - datetime.now(timezone.utc)).total_seconds() - 75
        # Seal the regular report first. Skip on a slow capture, clock jump or late wake.
        if 15 <= delay <= 115:
            time.sleep(delay)
            if 45 <= (tip - datetime.now(timezone.utc)).total_seconds() <= 76:
                extra = observe(paths)
                extra["phase"] = "FINAL_75S"
                failed |= not extra["ingested"]
                for d in sorted(late_slot[tip]):
                    report(paths, d, datetime.now(timezone.utc), extra)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(tick(default_paths()))
