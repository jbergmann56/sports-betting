"""Separate NBA intraday capture, standard daily recording and snapshot comparison."""
import csv
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from gambling import cli
from gambling.bovada import fetch_board
from gambling.config import default_paths
from .common import CENTRAL, PipelineError, capture_slates, git_commit, sha
from .nba_run import RUNS, run_nba_board
from .run_archive import seal, verify


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def number(value):
    if value in (None, ""):
        return None
    n = float(value)
    if not math.isfinite(n):
        raise ValueError("Nonfinite value")
    return n


def index(rows):
    by = {}
    for r in rows:
        key = tuple(r[k] for k in ("event_id", "market", "side", "model_release_id"))
        if key in by:
            raise ValueError(f"Ambiguous contract {key}")
        by[key] = r
    return by


def value(r):
    native = number(r.get("ev"))
    broad = number(r.get("research_ev"))
    if native is not None and (native > 0 or broad is None or broad <= 0):
        return "NATIVE", native
    if broad is not None:
        return r.get("research_release_id") or "RESEARCH", broad
    return "", None


def compare(previous, current):
    """One change per event, market, side and frozen release. No cross-basis EV deltas."""
    old, new = index(previous), index(current)
    changes = []
    for key in sorted(old.keys() | new.keys()):
        a, b = old.get(key, {}), new.get(key, {})
        ref = b or a
        row = {k: ref[k] for k in ("event_id", "away", "home", "market", "side", "model_release_id")}
        for prefix, q in (("previous", a), ("current", b)):
            for field in ("quote_id", "quote_as_of_utc", "line", "american_odds", "quote_status", "nba_signal_status"):
                row[prefix + "_" + field] = q.get(field)
            row[prefix + "_basis"], row[prefix + "_ev"] = value(q)
        row.update(ev_change_pp=None, signal="UNKNOWN")
        if not b:
            movement = "OFF_BOARD"
        elif b.get("quote_status") != "OFFERED_PREGAME" or number(b.get("american_odds")) is None:
            movement = "UNAVAILABLE"
        elif not a or a.get("quote_status") != "OFFERED_PREGAME":
            movement = "NO_PRIOR_PRICE"
        elif (a["away"], a["home"]) != (b["away"], b["home"]):
            movement = "IDENTITY_MISMATCH"
        elif datetime.fromisoformat(b["quote_as_of_utc"]) <= datetime.fromisoformat(a["quote_as_of_utc"]):
            movement = "STALE"
        else:
            movement = ("LINE_CHANGED" if number(a["line"]) != number(b["line"]) else
                        "PRICE_CHANGED" if number(a["american_odds"]) != number(b["american_odds"]) else "UNCHANGED")
            x, y = row["previous_ev"], row["current_ev"]
            if x is not None and y is not None:
                row["signal"] = ("NEW" if x <= 0 < y else "REMOVED" if y <= 0 < x else
                                 "EXISTING" if y > 0 else "NOT_A_SIGNAL")
            if x is not None and y is not None and row["previous_basis"] == row["current_basis"]:
                row["ev_change_pp"] = round((y - x) * 100, 8)
        row["movement"] = movement
        changes.append(row)
    return changes


def previous(data, day, before):
    """Manual pastes are not timestamped public-feed baselines."""
    for folder in sorted((data / RUNS).glob(f"*/*/slates/{day}"), reverse=True):
        if folder.parent.parent.name >= before or not (folder / "manifest.json").is_file():
            continue
        if verify(folder)["status"] != "INTACT":
            raise PipelineError(f"Baseline seal failed: {folder}")
        meta = json.loads((folder / "manifest.json").read_text())
        if meta["inputs"]["board"]["source_kind"] == "PUBLIC_FEED_CAPTURE":
            return folder
    return None


def write_changes(run, out):
    folder = Path(run["run_dir"])
    if verify(folder)["status"] != "INTACT":
        raise PipelineError("Current archive verification failed")
    changes, sources = [], {}
    for day in run["dates"]:
        baseline = run["slates"][day]["previous"]
        prior = Path(baseline) if baseline else None
        if prior and verify(prior)["status"] != "INTACT":
            raise PipelineError(f"Baseline seal failed: {prior}")
        now = folder / "slates" / day / "betsheet_v1.csv"
        sources[day] = dict(current_sha256=sha(now), previous=str(prior) if prior else None,
                            previous_sha256=sha(prior / "betsheet_v1.csv") if prior else None)
        for change in compare(read(prior / "betsheet_v1.csv") if prior else [], read(now)):
            changes.append(dict(slate=day, **change))
    if not changes:
        raise PipelineError("No ledger rows")
    with (out / "changes.csv").open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(changes[0]))
        writer.writeheader()
        writer.writerows(changes)
    return dict(sources=sources, movement=Counter(r["movement"] for r in changes),
                signals=Counter(r["signal"] for r in changes))


def pregame_input(quotes, out, now, report):
    """Drop entire tipped/live events, even if a cached response still offers them."""
    rows = read(quotes)
    excluded = {}
    for row in rows:
        event = row["event_id"]
        if not event or not row["start_utc"]:
            raise PipelineError("Missing NBA event ID or start time")
        if row["live"].lower() in ("1", "true"):
            excluded[event] = "LIVE"
        elif datetime.fromisoformat(row["start_utc"]) <= now:
            excluded.setdefault(event, "STARTED")
    report.update(cutoff_utc=now.isoformat(), excluded_events=excluded, excluded_rows=0)
    if not excluded:
        return quotes
    kept = [r for r in rows if r["event_id"] not in excluded]
    path = out / "pregame.csv"
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(kept)
    report.update(excluded_rows=len(rows) - len(kept), pregame_sha256=sha(path))
    return path


def board_started(cap):
    from . import nba_espn_bpi
    return nba_espn_bpi.board_started(cap)


def capture_bpi(paths, start):
    """ESPN BPI for today and tomorrow (Central), taken before the board so it is comparable. Never fatal."""
    from datetime import timedelta
    from . import nba_espn_bpi
    today = start.astimezone(CENTRAL).date()
    try:
        return nba_espn_bpi.capture([today.isoformat(), (today + timedelta(days=1)).isoformat()], paths.captures)
    except Exception:  # noqa: BLE001 - the daily run records "no ESPN BPI capture" per row instead
        return None


def refresh(paths):
    start = datetime.now(timezone.utc)
    out = paths.data_dir / "reports" / "nba-intraday" / start.strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True, exist_ok=False)
    result = dict(status="BLOCKED", started=start.isoformat(), commit=git_commit())
    try:
        capture_bpi(paths, start)
        capture = fetch_board(["NBA"], paths.captures)
        cap = Path(capture.run_dir)
        quotes = cap / "quotes.csv"
        result.update(capture=capture.run_id, quotes_sha256=sha(quotes))
        if not capture.ok:
            raise PipelineError("Capture failed or stale; no earlier capture substituted")
        if cli.main(["ingest", str(cap)], paths):
            raise PipelineError("Ingest failed")
        now = datetime.now(timezone.utc)
        quotes = pregame_input(quotes, out, now, result)
        dates = capture_slates(quotes, "NBA", now.astimezone(CENTRAL).date().isoformat())
        if not dates:
            result.update(status="NO_PREGAME", reason="No upcoming NBA games on this feed")
            return 0
        offers = 0
        for r in read(quotes):
            if r["quote_status"] != "OFFERED_PREGAME":
                continue
            offers += 1
            timestamp = datetime.fromisoformat(r["snapshot_as_of_utc"])
            if not (r["price_id"] and r["market_id"] and r["outcome_id"]):
                raise PipelineError(f"Missing quote IDs for NBA event {r['event_id']}")
            if not 0 <= (now - timestamp).total_seconds() <= capture.config.max_age_seconds:
                raise PipelineError(f"Stale or future price for NBA event {r['event_id']}")
        if not offers:
            result.update(status="NO_PRICES", reason="No main markets offered pregame")
            return 0
        accounts = paths.data_dir / "accounts" / "accounts.sqlite"
        # Same step as `morning NBA`: the weekly Bovada import usually lands after the 7:00 run, so without it the
        # 4:30 PM sheet showed RELINK_REQUIRED in every cash column on import day. Never fatal.
        result["links_rc"] = cli._refresh_links(paths)
        run = run_nba_board(quotes, paths.data_dir, paths.database, dates=dates, now=now, previous_lookup=previous,
                            accounts_db=accounts if accounts.is_file() else None, bref_fallback=True,
                            # the capture_bpi() taken just before the board; the scored quotes are a filtered copy
                            # in the report folder, so the board request time comes from the capture itself
                            espn_bpi_root=paths.captures, espn_bpi_board_started=board_started(cap))
        result.update(run=run["run_id"], folder=run["run_dir"], skipped=run["dates_not_scored"])
        result.update(write_changes(run, out))
        if cli._report_nba_run(SimpleNamespace(no_record=False), paths, paths.database, run, quotes):
            raise PipelineError("Daily recording or input pins incomplete")
        result["status"] = "PARTIAL" if result["skipped"] else "OK"
        return 0
    except Exception as exc:
        result["reason"] = f"{type(exc).__name__}: {exc}"
        return 1
    finally:
        result["finished"] = datetime.now(timezone.utc).isoformat()
        (out / "report.json").write_text(json.dumps(result, indent=2), encoding="utf8")
        seal(out)
        print(out, result)


def main() -> int:
    from gambling.ops import disk
    paths = default_paths()
    return disk.preflight(paths.data_dir, "nba intraday") or refresh(paths)


if __name__ == "__main__":
    raise SystemExit(main())
