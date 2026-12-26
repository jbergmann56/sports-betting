"""ESPN BPI Matchup Predictor capture -> external moneyline EV comparison (comparison only).

A free, public pregame baseline alongside Dunks & Threes (user request 2026-12-25: "find another free source that
is similar for pre-game info"). Nothing here changes a model probability, tier, authorization or Kelly value: the
only fields written are ``ESPN BPI EV`` and ``ESPN BPI Status`` on full-market rows.

Source facts verified 2026-12-26 (docs/sports/nba.md, "ESPN BPI"):
- ``site.api.espn.com/.../nba/scoreboard?dates=YYYYMMDD`` lists the date's events (id, tip, state, home/away team).
- ``.../nba/summary?event=<id>`` carries ``predictor`` ("Matchup Predictor"): ``homeTeam.gameProjection`` and
  ``awayTeam.gameProjection`` are win percentages with one decimal that sum to 100. ESPN publishes it before tip and
  drops it once the game starts, so a value is only read from a summary whose own state is ``pre``.
- No sign-in or subscription; the same host the results fetcher already uses.

Capture before the board: ``capture`` runs before the Bovada fetch (``morning NBA`` and the intraday refresh do this),
writes every response's original bytes, URL, HTTP status, SHA-256 and its own retrieval time (never one time for
differently timed pulls) to ``<captures>/espn_bpi/<utc>/``. ``apply_capture`` then requires, per row, that the game's
summary was retrieved before the row's Bovada quote and before tip, and not more than ``MAX_AGE`` earlier than the
quote. Only the win probability is converted (moneyline); spreads and totals get no BPI value.
"""
from __future__ import annotations

import hashlib
import json
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Iterable, Optional

from gambling.scoring.pricing import net_multiple

BASE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
SCOREBOARD_URL = BASE + "/scoreboard?dates={ymd}"
SUMMARY_URL = BASE + "/summary?event={event}"
FOLDER = "espn_bpi"
CAPTURE_FILE = "capture.json"
MAX_AGE = timedelta(hours=2)
METHOD = "ESPN BPI Matchup Predictor gameProjection (one decimal, percent) for the row's side"
NO_CONVERSION = "UNAVAILABLE: ESPN BPI publishes a win probability only; BPI EV is moneyline only"
NOT_CAPTURED = "UNAVAILABLE: no ESPN BPI capture taken before this run"
STATUS_LABEL = "SUPPLIED_UNCERTIFIED (comparison only; never authorizes)"


def _utc(value) -> datetime:
    t = value if isinstance(value, datetime) else datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("ESPN BPI times need an explicit timezone")
    return t.astimezone(timezone.utc)


def _get(url: str, opener: Callable, clock: Callable[[], datetime]) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "gambling-research/1 (personal analysis)"})
    retrieved = clock()
    try:
        with opener(req, timeout=20) as resp:
            raw, status, error = resp.read(), getattr(resp, "status", 200), None
    except urllib.error.HTTPError as exc:
        raw, status, error = (exc.read() if hasattr(exc, "read") else b""), exc.code, f"HTTP {exc.code}"
    except (urllib.error.URLError, OSError) as exc:
        raw, status, error = b"", None, f"FETCH_FAILED: {type(exc).__name__}: {exc}"
    if error is None and status != 200:
        error = f"HTTP {status}"
    return dict(url=url, retrieved_utc=retrieved.isoformat(), http_status=status, bytes=raw, error=error)


def capture(dates: Iterable[str], captures_dir: Path, *, opener: Callable = urllib.request.urlopen,
            clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc)) -> Path:
    """Fetch the scoreboard and each event's summary for ``dates`` (YYYY-MM-DD); write a new capture folder.

    Never raises for a source problem: refusals, network errors and unreadable responses are recorded per request.
    """
    started = clock()
    base = Path(captures_dir) / FOLDER / started.strftime("%Y%m%dT%H%M%S%fZ")
    base.parent.mkdir(parents=True, exist_ok=True)
    folder, n = base, 0
    while True:            # never reuse a folder: a same-instant second capture gets a suffix
        try:
            folder.mkdir()
            break
        except FileExistsError:
            n += 1
            folder = base.with_name(f"{base.name}_{n}")
    requests = []

    def keep(rec: dict, name: str, **extra) -> dict:
        (folder / name).write_bytes(rec["bytes"])
        entry = {k: rec[k] for k in ("url", "retrieved_utc", "http_status", "error")}
        entry.update(file=name, sha256=hashlib.sha256(rec["bytes"]).hexdigest(), **extra)
        requests.append(entry)
        return entry

    for date in sorted(set(dates)):
        ymd = date.replace("-", "")
        rec = _get(SCOREBOARD_URL.format(ymd=ymd), opener, clock)
        entry = keep(rec, f"scoreboard_{ymd}.json", kind="scoreboard", date=date)
        if entry["error"]:
            continue
        try:
            events = [e["id"] for e in json.loads(rec["bytes"])["events"]]
        except (ValueError, KeyError, TypeError) as exc:
            entry["error"] = f"PARSE_FAILED: {type(exc).__name__}: {exc}"
            continue
        for event in events:
            keep(_get(SUMMARY_URL.format(event=event), opener, clock), f"summary_{event}.json",
                 kind="summary", date=date, event_id=str(event))
    meta = dict(source="ESPN BPI Matchup Predictor", started_utc=started.isoformat(),
                finished_utc=clock().isoformat(), dates=sorted(set(dates)), requests=requests)
    (folder / CAPTURE_FILE).write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return folder


def _competitors(comp: dict) -> dict:
    out = {}
    for c in comp["competitors"]:
        out[c["homeAway"]] = dict(id=str(c["id"]), abbr=c["team"]["abbreviation"],
                                  name=c["team"]["displayName"], nickname=c["team"].get("name"))
    if set(out) != {"home", "away"}:
        raise ValueError("an event without exactly one home and one away team")
    return out


def _game(event: dict, summary_entry: Optional[dict], summary: Optional[dict]) -> dict:
    comp = event["competitions"][0]
    teams = _competitors(comp)
    g = dict(event_id=str(event["id"]), away=teams["away"], home=teams["home"], start_utc=_utc(event["date"]).isoformat(),
             scoreboard_state=event["status"]["type"]["state"], state=None, home_win_p=None, retrieved_utc=None,
             url=None, sha256=None, error=None)
    if summary_entry is None:
        g["error"] = "no summary request recorded for this event"
        return g
    g.update(retrieved_utc=summary_entry["retrieved_utc"], url=summary_entry["url"], sha256=summary_entry["sha256"])
    if summary_entry["error"]:
        g["error"] = summary_entry["error"]
        return g
    try:
        hc = summary["header"]["competitions"][0]
        g["state"] = hc["status"]["type"]["state"]
        st = _competitors(hc)
        if (st["home"]["id"], st["away"]["id"]) != (teams["home"]["id"], teams["away"]["id"]):
            raise ValueError("summary teams differ from the scoreboard")
        pred = summary.get("predictor")
        if not pred:
            g["error"] = "NO_PREDICTOR: the summary carries no Matchup Predictor"
            return g
        if (str(pred["homeTeam"]["id"]), str(pred["awayTeam"]["id"])) != (teams["home"]["id"], teams["away"]["id"]):
            raise ValueError("predictor team ids differ from the scoreboard home/away ids")
        home, away = float(pred["homeTeam"]["gameProjection"]), float(pred["awayTeam"]["gameProjection"])
        if not (0 < home < 100 and 0 < away < 100) or abs(home + away - 100) > 0.2:
            raise ValueError(f"predictor percentages {home}/{away} do not form a probability")
        g["home_win_p"] = home / 100
    except (ValueError, KeyError, TypeError, IndexError) as exc:
        g["error"] = f"PARSE_FAILED: {type(exc).__name__}: {exc}"
    return g


def load_capture(folder: Path) -> dict:
    """Read a capture folder: verify each file against its recorded SHA-256; parse games. Errors are recorded."""
    folder = Path(folder)
    meta = json.loads((folder / CAPTURE_FILE).read_text(encoding="utf-8"))
    files = {}
    for r in meta["requests"]:
        raw = (folder / r["file"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != r["sha256"]:
            raise ValueError(f"ESPN BPI capture file changed after capture: {folder / r['file']}")
        files[r["file"]] = raw
    capture_sha = hashlib.sha256((folder / CAPTURE_FILE).read_bytes()).hexdigest()
    games, errors = [], []
    summaries = {r["event_id"]: r for r in meta["requests"] if r["kind"] == "summary"}
    for r in (r for r in meta["requests"] if r["kind"] == "scoreboard"):
        if r["error"]:
            errors.append(f"{r['date']}: scoreboard {r['error']}")
            continue
        try:
            events = json.loads(files[r["file"]])["events"]
        except (ValueError, KeyError) as exc:
            errors.append(f"{r['date']}: scoreboard PARSE_FAILED: {exc}")
            continue
        for e in events:
            s = summaries.get(str(e["id"]))
            body = None
            if s and not s["error"]:
                try:
                    body = json.loads(files[s["file"]])
                except ValueError as exc:
                    s = dict(s, error=f"PARSE_FAILED: {exc}")
            try:
                g = _game(e, s, body)
            except (ValueError, KeyError, TypeError, IndexError) as exc:
                errors.append(f"event {e.get('id')}: PARSE_FAILED: {exc}")
                continue
            g["date"] = r["date"]
            games.append(g)
    return dict(folder=str(folder), capture_sha256=capture_sha, started_utc=meta["started_utc"],
                finished_utc=meta["finished_utc"], dates=meta["dates"], games=games, errors=errors)


def latest_capture(captures_dir: Path, slate: str, before) -> Optional[Path]:
    """Newest capture folder that covers ``slate`` and finished before ``before`` (UTC)."""
    root = Path(captures_dir) / FOLDER
    if not root.is_dir():
        return None
    cutoff = _utc(before)
    for folder in sorted((p for p in root.iterdir() if (p / CAPTURE_FILE).is_file()), reverse=True):
        try:
            meta = json.loads((folder / CAPTURE_FILE).read_text(encoding="utf-8"))
        except ValueError:
            continue
        if slate in meta.get("dates", []) and _utc(meta["finished_utc"]) <= cutoff:
            return folder
    return None


def _match(games: list[dict], away: str, home: str) -> Optional[dict]:
    def same(name: str, team: dict) -> bool:
        n = name.strip().lower()
        return n == team["name"].lower() or n == team["abbr"].lower() or (
            bool(team.get("nickname")) and n.endswith(team["nickname"].lower()))
    hits = [g for g in games if same(away, g["away"]) and same(home, g["home"])]
    return hits[0] if len(hits) == 1 else None


def board_started(capture_dir: Path) -> Optional[str]:
    """When our first Bovada request of that capture was sent (``manifest.json`` ``started_utc``), or None."""
    try:
        return json.loads((Path(capture_dir) / "manifest.json").read_text(encoding="utf-8"))["started_utc"]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def apply_capture(rows: list[dict], cap: Optional[dict], events: dict, board_started_utc: Optional[str] = None) -> dict:
    """Write ESPN BPI EV/Status on full-market rows. ``events`` maps Bovada event id -> (away, home, start UTC).

    Chronology reference: ``board_started_utc`` (when we sent our first Bovada request for the board) when known.
    "Quote As-Of UTC" is the Bovada CDN snapshot time (server Date minus Age), which can precede our request by
    seconds or minutes, so a BPI pull taken just before the board can be "after" it although both were in hand
    together before any price was seen (2026-12-26 7:00 AM: snapshot 13:04:17, BPI 13:04:17.9-18.7, board request
    13:04:21.3). Without a board time (pasted boards) the quote as-of time is the reference."""
    counts = dict(rows=0, valid=0, by_reason={})

    def mark(row, ev, status):
        row["ESPN BPI EV"], row["ESPN BPI Status"] = ev, status
        key = "VALID" if ev is not None else status.split(":")[0]
        counts["by_reason"][key] = counts["by_reason"].get(key, 0) + 1

    for row in rows:
        counts["rows"] += 1
        if row.get("Market") != "Moneyline":
            mark(row, None, NO_CONVERSION)
            continue
        if cap is None:
            mark(row, None, NOT_CAPTURED)
            continue
        if cap.get("error"):
            mark(row, None, f"UNAVAILABLE: ESPN BPI capture {cap['error']} ({cap['folder']})")
            continue
        ev_info = events.get(str(row.get("Event ID")))
        if not ev_info:
            mark(row, None, "UNAVAILABLE: Bovada event identity not available for ESPN matching")
            continue
        away, home, start = ev_info
        g = _match(cap["games"], away, home)
        if g is None:
            mark(row, None, f"UNAVAILABLE: {away} @ {home} not found once in the ESPN BPI capture ({cap['folder']})")
            continue
        ref = f"ESPN event {g['event_id']}; {g['url']}; sha256 {(g['sha256'] or '')[:16]}"
        if g["error"]:
            mark(row, None, f"UNAVAILABLE: ESPN summary {g['error']} ({ref})")
            continue
        got = _utc(g["retrieved_utc"])
        tip = _utc(start) if start else _utc(g["start_utc"])
        if g["state"] != "pre" or got >= tip:
            mark(row, None, f"UNAVAILABLE_NOT_PREGAME: game state {g['state']} at retrieval {g['retrieved_utc']}; "
                            f"post-tip values are never used ({ref})")
            continue
        quote = _utc(row["Quote As-Of UTC"])
        board = _utc(board_started_utc) if board_started_utc else None
        anchor, what = (board, "the Bovada board request") if board else (quote, "the Bovada quote")
        if got > anchor:
            mark(row, None, f"UNAVAILABLE_CHRONOLOGY: BPI retrieved {g['retrieved_utc']}, after {what} "
                            f"{anchor.isoformat()}; capture BPI before the board ({ref})")
            continue
        if anchor - got > MAX_AGE:
            mark(row, None, f"UNAVAILABLE_STALE: BPI retrieved {g['retrieved_utc']}, more than "
                            f"{MAX_AGE.total_seconds() / 3600:g} h before {what} {anchor.isoformat()} ({ref})")
            continue
        odds = float(row["American Odds"])
        if abs(odds) < 100:
            raise ValueError("Invalid quoted American odds")
        p = g["home_win_p"] if row.get("Side") == "Home" else 1 - g["home_win_p"]
        ev = net_multiple(odds) * p - (1 - p)
        timing = (f"retrieved {g['retrieved_utc']}; board request {anchor.isoformat()}; Bovada snapshot "
                  f"{quote.isoformat()}" if board else f"retrieved {g['retrieved_utc']}")
        mark(row, ev, f"SUPPLIED_UNCERTIFIED: {ref}; {METHOD}; p_win {p:.3f}; {timing}")
        counts["valid"] += 1
    return counts
